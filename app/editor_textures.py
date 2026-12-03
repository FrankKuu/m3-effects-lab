"""Prepare creation DDS dependencies before opening the official editor."""
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import tempfile
from .studio_export import child_casefold

DEFAULT_DIRECTORY = Path(r'D:\StarCraft II\Mods\TestModelAndText.SC2Mod\Assets\Textures')


def plan_textures(service, model_path, destination):
    model = Path(model_path).resolve(strict=True)
    if not service.studio.contains(model) or model.suffix.lower() != '.m3':
        raise ValueError('只能同步创作台模型的贴图')
    root = Path(destination).expanduser().resolve()
    if not root.is_dir():
        raise ValueError('请选择已存在的模组 Assets/Textures 文件夹：' + str(root))
    report = service.inspect(model)
    if report['missingTextures']:
        raise ValueError('缺失贴图，未打开官方预览：' + ', '.join(report['missingTextures']))
    files = {}; skipped = []
    protected = [p.resolve() for p in (service.studio.root, service.library.root) if p]
    for reference, resolved in report['texturePaths'].items():
        source = Path(resolved).resolve()
        if service.library.root and source.is_relative_to(service.library.root.resolve()):
            if source.name not in skipped: skipped.append(source.name)
            continue
        ref = PureWindowsPath(reference)
        parts = ref.parts
        if (ref.is_absolute() or ref.drive or len(parts) < 3 or
                [p.casefold() for p in parts[:2]] != ['assets', 'textures'] or
                any(p in ('.', '..') or ':' in p for p in parts[2:])):
            raise ValueError('官方预览的作品贴图需使用 Assets/Textures/ 相对路径：' + reference)
        if source.suffix.lower() != '.dds' or ref.suffix.lower() != '.dds':
            raise ValueError('官方预览同步仅支持 DDS：' + reference)
        target = root
        for part in parts[2:]: target = child_casefold(target, part)
        target = target.resolve()
        if not target.is_relative_to(root) or any(target.is_relative_to(p) for p in protected):
            raise ValueError('贴图目标不能越出指定目录或覆盖源素材：' + str(target))
        if target.exists() and not target.is_file():
            raise ValueError('贴图文件名已被目录占用：' + str(target))
        data = source.read_bytes()
        if not data.startswith(b'DDS '): raise ValueError('无效 DDS 文件：' + str(source))
        if target in files and files[target] != data:
            raise ValueError('同名贴图内容冲突：' + reference)
        files[target] = data
    return dict(model=str(model), destination=str(root), files=files, skippedLibraryTextures=skipped)


def sync_textures(service, plan):
    written = []; reused = []; backups = []; verified = []
    for target, data in plan['files'].items():
        previous = target.read_bytes() if target.exists() else None
        if previous == data:
            reused.append(str(target))
        else:
            if previous is not None:
                folder = service.output / 'editor-texture-backups'
                folder.mkdir(parents=True, exist_ok=True)
                backup = folder / (hashlib.sha256(previous).hexdigest() + '.dds')
                if not backup.exists(): backup.write_bytes(previous)
                if backup.read_bytes() != previous: raise OSError('旧贴图备份校验失败')
                backups.append(dict(target=str(target), backup=str(backup)))
            target.parent.mkdir(parents=True, exist_ok=True)
            fd, name = tempfile.mkstemp(prefix='.m3-lab-', suffix='.tmp', dir=target.parent)
            tmp = Path(name)
            try:
                with os.fdopen(fd, 'wb') as stream: stream.write(data)
                # Refuse an unexpected change since the backup/preflight read.
                if (target.read_bytes() if target.exists() else None) != previous:
                    raise OSError('同步期间目标贴图发生变化：' + str(target))
                os.replace(tmp, target)
            finally:
                if tmp.exists(): tmp.unlink()
            written.append(str(target))
        digest = hashlib.sha256(data).hexdigest()
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise OSError('贴图复制后校验失败：' + str(target))
        verified.append(dict(path=str(target), sha256=digest))
    result = {k: v for k, v in plan.items() if k != 'files'}
    result.update(written=written, reused=reused, backups=backups, textures=verified)
    (service.output / 'editor-texture-sync.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    return result


def prepare_with_dialog(service, model_path, parent):
    # Called on the Qt main thread. Ordinary library previews need no sync.
    if not service.studio.contains(model_path): return dict(textures=[])
    settings = service.output / 'editor-texture-settings.json'
    destination = DEFAULT_DIRECTORY
    if settings.is_file():
        try: destination = Path(json.loads(settings.read_text(encoding='utf-8'))['directory'])
        except (OSError, ValueError, KeyError, TypeError): pass
    if not destination.is_dir():
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QDialogButtonBox, QFileDialog
        dialog = QDialog(parent); dialog.setWindowTitle('官方预览贴图目录'); dialog.resize(680, 160)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel('默认目录不存在，请填写编辑器所加载模组的 Assets/Textures 文件夹。'))
        row = QHBoxLayout(); field = QLineEdit(str(destination)); field.setObjectName('editor-texture-directory')
        browse = QPushButton('浏览…'); row.addWidget(field); row.addWidget(browse); layout.addLayout(row)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText('同步并预览')
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText('取消')
        buttons.accepted.connect(dialog.accept); buttons.rejected.connect(dialog.reject); layout.addWidget(buttons)
        def choose():
            chosen = QFileDialog.getExistingDirectory(dialog, '选择模组 Assets/Textures 文件夹', field.text())
            if chosen: field.setText(chosen)
        browse.clicked.connect(choose)
        if dialog.exec() != QDialog.DialogCode.Accepted: return dict(cancelled=True)
        if not field.text().strip(): raise ValueError('请填写模组贴图文件夹')
        destination = Path(field.text().strip())
    result = sync_textures(service, plan_textures(service, model_path, destination))
    try: settings.write_text(json.dumps({'directory': result['destination']}, ensure_ascii=False), encoding='utf-8')
    except OSError: pass
    return result

"""Export a creation and its own DDS dependencies without modifying sources."""
from pathlib import Path
import os,struct,tempfile
from .m3file import M3File,SCHEMA

def child_casefold(parent,name):
    matches=[p for p in parent.iterdir() if p.name.casefold()==name.casefold()] if parent.exists() else []
    if len(matches)>1:raise ValueError(f'存在多个大小写相同的名称：{parent / name}')
    return matches[0] if matches else parent/name

def export_model_bytes(model,texture_names):
    """Repoint LAYR strings to portable Assets/Textures names; retain all other blocks."""
    data=bytearray(model.data);blocks=list(model.blocks);strings={};changed=False
    for layer in model.entries('LAYR'):
        old=model.deref(layer['imagePath'])
        if not old:continue
        new='Assets/Textures/'+texture_names[old]
        if old.replace('\\','/').casefold()==new.casefold():continue
        if new not in strings:
            raw=new.encode('utf-8')+b'\0';data.extend(bytes((-len(data))%16))
            strings[new]=(len(raw),len(blocks),0)
            blocks.append(dict(tag='CHAR',offset=len(data),entries=len(raw),version=0));data.extend(raw)
        field=next(f for f in SCHEMA.layout('LAYR',layer['_version'])[0] if f['name']=='imagePath')
        struct.pack_into('<III',data,layer['_offset']+field['offset'],*strings[new]);changed=True
    if changed:
        data.extend(bytes((-len(data))%16));offset=len(data)
        for b in blocks:data.extend(struct.pack('<4sIII',b['tag'][::-1].encode(),b['offset'],b['entries'],b['version']))
        struct.pack_into('<II',data,4,offset,len(blocks))
    return bytes(data)

def plan_export(service,model_path,destination):
    source=Path(model_path).resolve();root=Path(destination).expanduser().resolve()
    if not service.studio.contains(source) or source.suffix.lower()!='.m3':raise ValueError('只能导出创作台中的 M3 作品')
    report=service.inspect(source)
    if report['missingTextures']:raise ValueError('无法导出，缺失贴图：'+', '.join(report['missingTextures']))
    models=child_casefold(root,'models');textures=child_casefold(root,'textures')
    if any(p.exists() and not p.is_dir() for p in (root,models,textures)):raise ValueError('目标路径或 models/textures 名称已被文件占用')
    protected=[service.studio.root,service.library.root]
    for directory in (root,models,textures):
        if any(p and directory.resolve().is_relative_to(p.resolve()) for p in protected):raise ValueError('导出位置不能位于创作台源文件夹或参考库中')
    names={};files={};skipped=[]
    for reference,resolved in report['texturePaths'].items():
        path=Path(resolved).resolve()
        if path.suffix.lower()!='.dds':raise ValueError('此导出功能仅支持 DDS 贴图：'+path.name)
        names[reference]=path.name
        if service.library.root and path.is_relative_to(service.library.root.resolve()):
            if path.name not in skipped:skipped.append(path.name)
            continue
        target=child_casefold(textures,path.name)
        content=path.read_bytes()
        if target in files and files[target]!=content:raise ValueError('作品存在冲突的同名贴图：'+path.name)
        files[target]=content
    model_target=child_casefold(models,source.name)
    files[model_target]=export_model_bytes(M3File(source),names)
    for target in files:
        if target.exists() and not target.is_file():raise ValueError('目标文件名已被文件夹占用：'+str(target))
        if any(p and target.resolve().is_relative_to(p.resolve()) for p in protected):raise ValueError('不能覆盖创作台或参考库源文件')
    conflicts=[str(p) for p,data in files.items() if p.exists() and p.read_bytes()!=data]
    return dict(root=root,models=models,textures=textures,model=model_target,files=files,conflicts=conflicts,skipped=skipped)

def write_export(plan,overwrite=False):
    # Check all conflicts before creating any output; identical files are reused.
    for path,data in plan['files'].items():
        if path.exists() and path.read_bytes()!=data and not overwrite:raise FileExistsError('目标存在不同内容的文件：'+str(path))
    staged=[];written=[];reused=[]
    try:
        for directory in (plan['models'],plan['textures']):directory.mkdir(parents=True,exist_ok=True)
        for path,data in plan['files'].items():
            if path.exists() and path.read_bytes()==data:reused.append(str(path));continue
            fd,tmp=tempfile.mkstemp(prefix='.m3-export-',suffix='.tmp',dir=path.parent)
            staged.append((Path(tmp),path))
            with os.fdopen(fd,'wb') as stream:stream.write(data)
        # Stage the DDS first and publish the M3 last, so a new M3 never points
        # at a not-yet-copied texture. Replacements are atomic per file.
        for tmp,path in staged:
            if overwrite:os.replace(tmp,path)
            else:
                # Windows rename refuses to overwrite a file created meanwhile.
                if path.exists():raise FileExistsError('导出期间目标文件发生变化：'+str(path))
                tmp.rename(path)
            written.append(str(path))
    finally:
        for tmp,_ in staged:
            if tmp.exists():tmp.unlink()
    return dict(destination=str(plan['root']),model=str(plan['model']),copiedTextures=[str(p) for p in plan['files'] if p!=plan['model']],skippedLibraryTextures=plan['skipped'],written=written,reused=reused)

def export_with_dialog(service,model_path,parent):
    from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QPushButton,QDialogButtonBox,QFileDialog,QMessageBox
    import json
    settings=service.output/'studio-export-settings.json'
    default=child_casefold(service.work_root,'assets')
    if settings.is_file():
        try:default=Path(json.loads(settings.read_text(encoding='utf-8'))['destination'])
        except (OSError,ValueError,KeyError):pass
    dialog=QDialog(parent);dialog.setWindowTitle('导出创作台模型');dialog.resize(620,180)
    layout=QVBoxLayout(dialog);layout.addWidget(QLabel('目标文件夹（通常为 assets，可填写新文件夹）'))
    row=QHBoxLayout();path=QLineEdit(str(default));path.setObjectName('export-directory');browse=QPushButton('浏览…');row.addWidget(path);row.addWidget(browse);layout.addLayout(row)
    layout.addWidget(QLabel('M3 → models　　作品 DDS → textures\n引用参考库的 DDS 保留引用，不复制。'))
    buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
    buttons.button(QDialogButtonBox.StandardButton.Save).setText('导出');buttons.button(QDialogButtonBox.StandardButton.Cancel).setText('取消');layout.addWidget(buttons)
    buttons.accepted.connect(dialog.accept);buttons.rejected.connect(dialog.reject)
    def choose():
        value=QFileDialog.getExistingDirectory(dialog,'选择目标 assets 文件夹',path.text())
        if value:path.setText(value)
    browse.clicked.connect(choose)
    if dialog.exec()!=QDialog.DialogCode.Accepted:return dict(cancelled=True)
    if not path.text().strip():raise ValueError('请选择导出文件夹')
    plan=plan_export(service,model_path,path.text().strip());overwrite=False
    if plan['conflicts']:
        answer=QMessageBox.question(parent,'替换已有文件？','以下文件内容不同，是否替换？\n\n'+'\n'.join(plan['conflicts']),QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)
        if answer!=QMessageBox.StandardButton.Yes:return dict(cancelled=True)
        overwrite=True
    result=write_export(plan,overwrite)
    try:settings.write_text(json.dumps({'destination':result['destination']},ensure_ascii=False),encoding='utf-8')
    except OSError:pass # Export success must not depend on saving a preference.
    return result

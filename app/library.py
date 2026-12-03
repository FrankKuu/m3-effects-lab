"""Discover the external reference library without bundling duplicate game assets."""
import json
from pathlib import Path


class ReferenceLibrary:
    def __init__(self, work_root):
        root = Path(work_root).resolve()
        candidates = [root / 'reference-library', root.parent.parent / 'reference-library']
        self.root = next((p for p in candidates if (p / 'catalog.json').is_file()), None)
        self.cached = None
        self.stamp = None

    def catalog(self):
        if self.root is None:
            return {'root': None, 'items': [], 'missingModels': 0,
                    'message': '未找到参考库。请把 reference-library 放在 EXE 旁，或从项目 dist/M3EffectsLab 启动。'}
        path = self.root / 'catalog.json'
        stamp = path.stat().st_mtime_ns
        if self.cached is not None and stamp == self.stamp:
            return self.cached
        data = json.loads(path.read_text(encoding='utf-8'))
        details = {v['path'].lower(): v for v in data['modelDetails']}
        items = []
        for entry in data['requestedModels']:
            if not entry.get('path'):
                continue
            model = (self.root / entry['path']).resolve()
            if not model.is_relative_to(self.root) or not model.is_file():
                continue
            detail = details.get(entry['path'].lower(), {})
            parts = Path(entry['path']).parts
            items.append({'path': str(model), 'relativePath': entry['path'], 'name': model.name,
                          'description': '；'.join(entry['descriptions']),
                          'category': parts[1] if len(parts) > 1 else 'other',
                          'particles': detail.get('particleEmitters', 0), 'ribbons': detail.get('ribbons', 0),
                          'missingTextures': sum(not d.get('path') for d in detail.get('dependencies', []))})
        missing = len(data['requestedModels']) - len(items)
        self.cached = {'root': str(self.root), 'items': items, 'missingModels': missing}
        if missing and not items:
            self.cached['message'] = f'清单有 {missing} 个模型。请添加本地模型，或将 .m3 文件拖入窗口。'
        self.stamp = stamp
        return self.cached


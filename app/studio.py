"""Browse authored creations; source and portable EXE share the same catalog."""
import json
from pathlib import Path

class Studio:
    def __init__(self, work_root, resource_root):
        root=Path(work_root).resolve()
        candidates=[root/'creations',root.parent.parent/'creations',Path(resource_root)/'creations']
        self.root=next((p.resolve() for p in candidates if (p/'catalog.json').is_file()),None)

    def contains(self,path):
        return self.root is not None and Path(path).resolve().is_relative_to(self.root)

    def catalog(self,register):
        if self.root is None:return dict(items=[],message='暂无作品。')
        data=json.loads((self.root/'catalog.json').read_text(encoding='utf-8'));items=[]
        for row in data.get('items',[]):
            path=(self.root/row['path']).resolve()
            if not self.contains(path) or not path.is_file():continue
            item={**row,'path':str(path)}
            thumb=(self.root/row.get('thumbnail','')).resolve()
            if self.contains(thumb) and thumb.is_file():item['thumbnailUrl']=register(thumb)
            items.append(item)
        return dict(items=items,root=str(self.root))

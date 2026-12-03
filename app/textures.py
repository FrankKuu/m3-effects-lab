"""Resolve texture basenames in the two user-selected locations, in order."""
from pathlib import Path


def texture_search_roots(model):
    model_dir = Path(model).resolve().parent
    roots = []
    for ancestor in (model_dir, *model_dir.parents):
        if ancestor.name.casefold() == 'assets':
            textures = next((p for p in ancestor.iterdir()
                             if p.is_dir() and p.name.casefold() == 'textures'), ancestor / 'textures')
            roots.append(textures)
            break  # Only the nearest Assets ancestor, even if its Textures is absent.
    if model_dir not in roots:
        roots.append(model_dir)
    return roots


class TextureResolver:
    def __init__(self, model):
        self.roots = texture_search_roots(model)
        self.files = {}
        for root in self.roots:
            if root.is_dir():
                for path in sorted(root.iterdir()):
                    if path.is_file():
                        self.files.setdefault(path.name.casefold(), path.resolve())

    def resolve(self, reference):
        # Embedded game paths and author-machine absolute paths supply only a name.
        name = reference.replace('\\', '/').rsplit('/', 1)[-1].casefold()
        return self.files.get(name)

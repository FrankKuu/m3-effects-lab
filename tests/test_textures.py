import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.textures import TextureResolver


class TextureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1] / 'output')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def file(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'test')
        return path.resolve()

    def test_nearest_assets_wins_over_outer_and_local(self):
        model = self.file('Assets/nested/aSsEtS/effects/model.m3')
        self.file('Assets/Textures/smoke.dds')
        self.file('Assets/nested/aSsEtS/effects/smoke.dds')
        nearest = self.file('Assets/nested/aSsEtS/TeXtUrEs/SMOKE.DDS')
        self.assertEqual(TextureResolver(model).resolve(r'Assets\Textures\smoke.dds'), nearest)

    def test_local_fallback_and_no_outer_fallback(self):
        model = self.file('Assets/nested/Assets/models/model.m3')
        local = self.file('Assets/nested/Assets/models/local.dds')
        self.file('Assets/Textures/outer.dds')
        resolver = TextureResolver(model)
        self.assertEqual(resolver.resolve('Assets/Textures/LOCAL.dds'), local)
        self.assertIsNone(resolver.resolve('outer.dds'))

    def test_without_assets_uses_only_model_directory(self):
        model = self.file('models/model.m3')
        local = self.file('models/glow.dds')
        other = self.file('textures/other.dds')
        resolver = TextureResolver(model)
        self.assertEqual(resolver.roots, [model.parent])
        self.assertEqual(resolver.resolve(r'X:\author\glow.dds'), local)
        self.assertIsNone(resolver.resolve(str(other)))


if __name__ == '__main__':
    unittest.main()

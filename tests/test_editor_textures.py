import sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.service import Service
from app.editor_textures import plan_textures, sync_textures, prepare_with_dialog
MODEL=ROOT/'creations/Assets/effects/sakura_fall/sakura_fall.m3'
SOURCE=ROOT/'creations/Assets/Textures/Sakura_Petals_3x3.dds'

class EditorTextureTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(dir=ROOT/'output');self.root=Path(self.temp.name)
  self.service=Service(self.root);self.dest=self.root/'模组/Assets/TeXtUrEs';self.dest.mkdir(parents=True)
 def tearDown(self):self.service.server.server_close();self.temp.cleanup()
 def test_sync_reuse_case_and_backup(self):
  target=self.dest/'SAKURA_PETALS_3X3.DDS';target.write_bytes(b'old DDS')
  result=sync_textures(self.service,plan_textures(self.service,MODEL,self.dest))
  self.assertEqual(target.read_bytes(),SOURCE.read_bytes());self.assertEqual(len(result['written']),1)
  self.assertEqual(Path(result['backups'][0]['backup']).read_bytes(),b'old DDS')
  self.assertEqual(len(list(self.dest.iterdir())),1)
  second=sync_textures(self.service,plan_textures(self.service,MODEL,self.dest))
  self.assertFalse(second['written']);self.assertEqual(second['reused'],[str(target)])
 def test_missing_source_or_target_blocks_copy(self):
  with self.assertRaisesRegex(ValueError,'已存在'):plan_textures(self.service,MODEL,self.dest/'absent')
  with patch.object(self.service,'inspect',return_value={'missingTextures':['absent.dds']}):
   with self.assertRaisesRegex(ValueError,'缺失贴图'):plan_textures(self.service,MODEL,self.dest)
  self.assertFalse(list(self.dest.iterdir()))
 def test_reference_preview_unchanged_and_reference_dds_skipped(self):
  source=next((ROOT/'reference-library').rglob('adept_collection_purifier_ricochetglaive_debuff.m3'))
  self.assertEqual(prepare_with_dialog(self.service,source,None),{'textures':[]})
  with tempfile.TemporaryDirectory(dir=ROOT/'creations') as folder:
   model=Path(folder)/'shared.m3';model.write_bytes(source.read_bytes())
   result=sync_textures(self.service,plan_textures(self.service,model,self.dest))
   self.assertEqual(len(result['skippedLibraryTextures']),1);self.assertFalse(result['textures'])
 def test_source_directory_and_traversal_rejected(self):
  with self.assertRaisesRegex(ValueError,'覆盖源素材'):plan_textures(self.service,MODEL,SOURCE.parent)
  for reference in ['Assets/Textures/../evil.dds','C:/other.dds','other.dds']:
   report={'missingTextures':[],'texturePaths':{reference:str(SOURCE)}}
   with patch.object(self.service,'inspect',return_value=report):
    with self.assertRaises(ValueError):plan_textures(self.service,MODEL,self.dest)
 def test_copy_error_propagates_and_leaves_original(self):
  target=self.dest/SOURCE.name;target.write_bytes(b'original')
  with patch('app.editor_textures.os.replace',side_effect=PermissionError('locked')):
   with self.assertRaises(PermissionError):sync_textures(self.service,plan_textures(self.service,MODEL,self.dest))
  self.assertEqual(target.read_bytes(),b'original');self.assertEqual(len(list(self.dest.iterdir())),1)

if __name__=='__main__':unittest.main()

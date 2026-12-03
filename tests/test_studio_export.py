import sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.service import Service
from app.m3file import M3File
from app.studio_export import plan_export,write_export,export_model_bytes

MODEL=ROOT/'creations/Assets/effects/sakura_fall/sakura_fall.m3'

class ExportTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(dir=ROOT/'output');self.root=Path(self.temp.name);self.service=Service(ROOT)
 def tearDown(self):self.service.server.server_close();self.temp.cleanup()
 def test_case_insensitive_paths_reopen_and_reuse(self):
  root=self.root/'ASSETS';(root/'MoDeLs').mkdir(parents=True);(root/'TeXtUrEs').mkdir()
  result=write_export(plan_export(self.service,MODEL,root))
  self.assertEqual(Path(result['model']).parent.name,'MoDeLs')
  self.assertEqual(Path(result['copiedTextures'][0]).parent.name,'TeXtUrEs')
  self.assertEqual(self.service.inspect(result['model'])['missingTextures'],[])
  self.assertEqual(len(list(root.iterdir())),2)
  second=write_export(plan_export(self.service,MODEL,root))
  self.assertEqual(len(second['reused']),2);self.assertFalse(second['written'])
 def test_reference_library_dds_is_not_copied(self):
  with tempfile.TemporaryDirectory(dir=ROOT/'creations') as folder:
   source=next((ROOT/'reference-library').rglob('adept_collection_purifier_ricochetglaive_debuff.m3'))
   model=Path(folder)/'shared.m3';model.write_bytes(source.read_bytes())
   result=write_export(plan_export(self.service,model,self.root/'assets'))
   self.assertFalse(result['copiedTextures']);self.assertEqual([n.casefold() for n in result['skippedLibraryTextures']],['storm_lightning_flipzaps1_orange.dds'])
   self.assertEqual(list((self.root/'assets/textures').iterdir()),[])
   self.assertEqual(M3File(result['model']).inspect()['textures'],M3File(model).inspect()['textures'])
 def test_conflicts_checked_before_any_writes(self):
  root=self.root/'assets';(root/'MODELS').mkdir(parents=True)
  existing=root/'MODELS/SAKURA_FALL.M3';existing.write_bytes(b'original')
  plan=plan_export(self.service,MODEL,root);self.assertEqual(plan['conflicts'],[str(existing)])
  with self.assertRaises(FileExistsError):write_export(plan)
  self.assertEqual(existing.read_bytes(),b'original');self.assertFalse((root/'textures').exists())
  result=write_export(plan,overwrite=True);self.assertEqual(Path(result['model']),existing)
  self.assertEqual(self.service.inspect(existing)['missingTextures'],[])
 def test_absolute_texture_reference_is_rebased(self):
  m=M3File(MODEL);name=m.inspect()['textures'][0]
  # First create a longer custom reference, then exercise export rebasing.
  with tempfile.TemporaryDirectory(dir=ROOT/'creations') as folder:
   path=Path(folder)/'custom.m3'
   path.write_bytes(export_model_bytes(m,{name:'nested/Sakura_Petals_3x3.dds'}))
   texture=Path(folder)/'Sakura_Petals_3x3.dds';texture.write_bytes((ROOT/'creations/Assets/Textures'/texture.name).read_bytes())
   result=write_export(plan_export(self.service,path,self.root/'assets'))
   report=self.service.inspect(result['model']);self.assertEqual(report['textures'],[name]);self.assertFalse(report['missingTextures'])
   self.assertEqual(len(M3File(result['model']).entries('PAR_')),1)
 def test_source_destination_is_rejected(self):
  with self.assertRaises(ValueError):plan_export(self.service,MODEL,ROOT/'creations/Assets')
  with self.assertRaises(ValueError):plan_export(self.service,MODEL,ROOT/'reference-library/Assets')

if __name__=='__main__':unittest.main()

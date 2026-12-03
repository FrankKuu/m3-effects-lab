import hashlib,json,struct,sys,tempfile,unittest
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.service import Service
from app.m3file import M3File
from app.studio import Studio

class StudioTests(unittest.TestCase):
 def test_dds_and_authored_binary(self):
  tex=ROOT/'creations/Assets/Textures/Sakura_Petals_3x3.dds'
  data=tex.read_bytes();self.assertEqual(data[84:88],b'DXT5');self.assertEqual(struct.unpack_from('<I',data,28)[0],10)
  with Image.open(tex) as im:
   self.assertEqual(im.size,(512,512));self.assertEqual(im.mode,'RGBA')
   self.assertEqual(im.getchannel('A').getextrema(),(0,255))
   for row in range(3):
    for col in range(3):
     cell=im.crop((round(col*512/3),round(row*512/3),round((col+1)*512/3),round((row+1)*512/3)))
     self.assertGreater(sum(a>40 for a in cell.getchannel('A').get_flattened_data()),600)
  model=ROOT/'creations/Assets/effects/sakura_fall/sakura_fall.m3';m=M3File(model);r=m.inspect();p=r['particles'][0]
  self.assertEqual(p['emissionAreaType'],4);self.assertAlmostEqual(p['emissionAreaSize']['initValue']['z'],1.8)
  self.assertEqual((p['numberOfColumns'],p['numberOfRows']),(3,3));self.assertEqual(r['materials'][0]['blendMode'],1)
  self.assertLess(p['zAcceleration'],0);self.assertEqual(r['textures'],['Assets/Textures/Sakura_Petals_3x3.dds'])
  self.assertTrue(r['materials'][0]['flags']&0x80000000,'Official geometry pass must be visible')
  rate_id=p['emissionRate']['header']['animId'];found=0
  self.assertNotEqual(rate_id,0xffffffff)
  for stc in m.entries('STC_'):
   for aid,ref in zip(m.deref(stc['animIds']),m.deref(stc['animRefs'])):
    if aid['value']!=rate_id:continue
    self.assertEqual(ref['value']>>16,5)
    track=m.deref(stc['sdr3'])[ref['value']&0xffff]
    self.assertTrue(all(v['value']==18. for v in m.deref(track['keys'])))
    found+=1
  self.assertEqual(found,len(m.entries('SEQS')))
  metadata=json.loads((model.parent/'creation.json').read_text(encoding='utf-8'))
  self.assertEqual(hashlib.sha256((ROOT/metadata['template']).read_bytes()).hexdigest(),metadata['templateSha256'])

 def test_creation_only_shared_textures_and_local_precedence(self):
  # Copy a real library model into a temporary creation folder. Its DDS is
  # absent locally, so this exercises Service.inspect rather than a mock.
  with tempfile.TemporaryDirectory(dir=ROOT/'creations') as folder:
   service=Service(ROOT)
   try:
    template=next((ROOT/'reference-library').rglob('adept_collection_purifier_ricochetglaive_debuff.m3'))
    path=Path(folder)/'shared.m3';path.write_bytes(template.read_bytes())
    r=service.inspect(path);self.assertEqual(r['missingTextures'],[])
    key=r['textures'][0];self.assertTrue(Path(r['texturePaths'][key]).is_relative_to(ROOT/'reference-library'))
    local=Path(folder)/Path(key).name;local.write_bytes(Path(r['texturePaths'][key]).read_bytes())
    self.assertEqual(Path(service.inspect(path)['texturePaths'][key]),local)
    with tempfile.TemporaryDirectory(dir=ROOT/'output') as external:
     other=Path(external)/'external.m3';other.write_bytes(template.read_bytes())
     self.assertEqual(service.inspect(other)['missingTextures'],[key])
   finally:service.server.server_close()

 def test_portable_catalog_fallback(self):
  with tempfile.TemporaryDirectory(dir=ROOT/'output') as folder:
   studio=Studio(folder,ROOT)
   self.assertEqual(studio.root,ROOT/'creations')
   rows=studio.catalog(lambda p:str(p))['items'];self.assertEqual(rows[0]['name'],'樱花飘落')
   self.assertFalse(studio.contains(ROOT/'reference-library'))

if __name__=='__main__':unittest.main()

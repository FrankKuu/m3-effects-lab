import hashlib
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.m3file import M3File,SCHEMA,ROOT
from app.service import Service

class M3Tests(unittest.TestCase):
    def setUp(self):
        self.source=ROOT/'examples/assets/models/storm_fx_fenix_base_laser_cast.m3'
        self.temp=tempfile.TemporaryDirectory(dir=ROOT/'output')
        self.addCleanup(self.temp.cleanup)
    def test_real_samples_and_version_offsets(self):
        expected={'NanaKey_EF_PlasmaBallV3_Trails.m3':(2,11),'WhiteBox.m3':(0,0),
                  'storm_fx_fenix_base_laser_cast.m3':(5,0),'storm_fx_fenix_base_laser_beam.m3':(0,2)}
        for p in (ROOT/'examples').rglob('*.m3'):
            info=M3File(p).inspect();self.assertEqual((len(info['particles']),len(info['ribbons'])),expected[p.name])
            json.dumps(info,allow_nan=False)
        self.assertEqual(SCHEMA.layout('PAR_',24)[1],1496)
        self.assertEqual(SCHEMA.layout('PAR_',23)[1],1492)
        fields={f['name']:f for f in SCHEMA.layout('PAR_',24)[0]}
        self.assertEqual(fields['flags']['offset'],0x4d0)
        self.assertEqual(fields['unknownf21cc980']['offset'],0xb0)
    def test_spline_endpoint_semantics(self):
        path=ROOT/'reference-library/Assets/effects/protoss/alarak_coop_airattack_missile/alarak_coop_airattack_missile.m3'
        source=M3File(path);report=source.inspect()
        self.assertEqual(len(report['ribbons']),2)
        for ribbon,bone in zip(report['ribbons'],[9,10]):
            endpoint=ribbon['endPointValues'][0]
            self.assertEqual(endpoint['boneIndex'],bone)
            self.assertEqual(endpoint['controlPoints'],[[0,0,0],[0,0,1],[0,0,1],[0,0,0]])
            self.assertEqual(endpoint['startTangentScale']['initValue'],1)
        self.assertEqual(path.read_bytes(),source.data)
    def test_mesh_emission_region_references(self):
        m=M3File(ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile/aiur_voidtendril_voidzone_missile.m3')
        report=m.inspect()
        self.assertEqual([p['emissionRegionIndices'] for p in report['particles']],[[],[0],[0],[0]])
        self.assertEqual(m.entries('REGN')[0]['numberOfFaceVertexIndices'],2880)
        self.assertEqual(m.data,m.path.read_bytes())
    def test_legacy_particles_without_mesh_emission_regions(self):
        path=ROOT/'reference-library/Assets/ui/feedback/aibeaconassault/aibeaconassault.m3'
        model=M3File(path)
        particles=model.entries('PAR_')
        self.assertEqual([p['_version'] for p in particles],[12,12])
        self.assertTrue(all('emissionRegions' not in p for p in particles))
        report=model.inspect()
        self.assertEqual([p['emissionRegionIndices'] for p in report['particles']],[[],[]])
        self.assertEqual([p['emissionAreaType'] for p in report['particles']],[0,0])
        self.assertEqual(model.data,path.read_bytes())
        json.dumps(report,allow_nan=False)
    def test_byte_preservation_and_rgba_roundtrip(self):
        original=M3File(self.source);out=Path(self.temp.name)/'edited.m3'
        original.patch_particles([{'index':0,'fields':{'emissionRate':41.5,'initialColor1':[1,2,3,4],'xAcceleration':-2.5}}],out)
        reread=M3File(out);particle=reread.entries('PAR_')[0]
        self.assertEqual(particle['emissionRate']['initValue'],41.5)
        self.assertEqual(particle['emissionRate']['header']['animId'],0xffffffff)
        self.assertEqual(particle['initialColor1']['initValue'],{'blue':3,'green':2,'red':1,'alpha':4})
        self.assertEqual(reread.inspect()['particles'][0]['xAcceleration'],-2.5)
        self.assertEqual(len(original.data),len(reread.data))
        f={x['name']:x for x in SCHEMA.layout('PAR_',24)[0]};base=particle['_offset'];allowed=set()
        for name in ['emissionRate','initialColor1','unknownf21cc980']:
            allowed.update(range(base+f[name]['offset'],base+f[name]['offset']+f[name]['size']))
        changed={i for i,(a,b) in enumerate(zip(original.data,reread.data)) if a!=b}
        self.assertTrue(changed<=allowed)
        self.assertEqual(original.data,self.source.read_bytes())
    def test_invalid_edit_never_creates_output(self):
        out=Path(self.temp.name)/'invalid.m3'
        for fields in [{'lifespan1':0},{'initialColor1':[999,2,3,4]},{'emissionRate':float('nan')},{'usedModel':'bad'}]:
            with self.assertRaises((ValueError,struct.error)):M3File(self.source).patch_particles([{'index':0,'fields':fields}],out)
            self.assertFalse(out.exists())
    def test_overwrite_rejected(self):
        with self.assertRaises(ValueError):M3File(self.source).patch_particles([],self.source)
    def test_bad_index_rejected(self):
        out=Path(self.temp.name)/'bad.m3';data=bytearray(self.source.read_bytes());struct.pack_into('<I',data,4,len(data)+1);out.write_bytes(data)
        with self.assertRaises(ValueError):M3File(out)
    def test_output_boundary(self):
        service=Service(ROOT);self.addCleanup(service.server.server_close)
        with self.assertRaises(ValueError):service.output_path('../../outside.m3','.m3')
    def test_template_creation(self):
        service=Service(ROOT);self.addCleanup(service.server.server_close)
        relative=Path(self.temp.name).relative_to(ROOT/'output')/'created.m3'
        result=service.dispatch('create_effect',{'output':str(relative),'fields':{'emissionRate':24.0}})
        parts=M3File(result['path']).entries('PAR_')
        self.assertEqual(parts[0]['emissionRate']['initValue'],24)
        self.assertEqual(parts[1]['emissionRate']['initValue'],0)

if __name__=='__main__':unittest.main()

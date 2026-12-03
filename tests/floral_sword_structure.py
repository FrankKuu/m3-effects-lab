"""Validate native-critical references and export provenance of the authored M3."""
from pathlib import Path
import hashlib,json,struct,sys,math
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.m3file import M3File,SCHEMA
from app.service import Service
from app.studio_export import plan_export

path=ROOT/'creations/Assets/effects/floral_sword_flight/floral_sword_flight.m3'
m=M3File(path)
checked=0
def refs(value):
 global checked
 if not isinstance(value,dict):return
 if set(value)=={'entries','index','flags'}:
  if value['entries']:
   assert value['index']<len(m.blocks),value
   assert value['entries']<=m.blocks[value['index']]['entries'],value
   m.deref(value);checked+=1
 else:
  for v in value.values():refs(v)
for tag in {b['tag'] for b in m.blocks}:
 for r in m.entries(tag):refs(r)
for mat in m.entries('MAT_'):
 assert mat['flags']&0x80000000
 layer_indices=[]
 for slot in ('diffuseLayer','specularLayer','alphaMaskLayer','normalLayer','emissiveLayer'):
  ref=mat[slot];assert ref['entries']==1,(slot,ref)
  assert m.blocks[ref['index']]['tag']=='LAYR'
  layer_indices.append(ref['index'])
 assert len(layer_indices)==len(set(layer_indices)), 'Native channel corrections must not alias layers'
particles=m.entries('PAR_');ribbon=m.entries('RIB_')[0]
for si,stc in enumerate(m.entries('STC_')):
 ids=[r['value'] for r in m.deref(stc['animIds'])]
 refs_=[r['value'] for r in m.deref(stc['animRefs'])]
 assert ids==sorted(set(ids))
 channels=dict(zip(ids,refs_))
 for pi,p in enumerate(particles):
  ref=channels[p['emissionRate']['header']['animId']];assert ref>>16==5
  track=m.deref(stc['sdr3'])[ref&65535];vals=m.deref(track['keys'])
  assert all((v['value']>0 if si in (0,1) else v['value']==0) for v in vals)
  if si==0:
   expected=[24,24,7.2,7.2] if pi<2 else [45,45]
   assert len(vals)==len(expected) and all(abs(v['value']-e)<1e-5 for v,e in zip(vals,expected))
 ref=channels[ribbon['active']['header']['animId']];assert ref>>16==11
 track=m.deref(stc['sdfg'])[ref&65535]
 assert m.blocks[track['keys']['index']]['tag']=='FLAG'
 assert [v['value'] for v in m.deref(track['keys'])]==([1,1] if si==1 else [0,0])
 if si==0:
  for mat in m.entries('MAT_'):
   layer=m.deref(mat['diffuseLayer'])[0];aid=layer['brightMult']['header']['animId']
   if aid in channels:
    ref=channels[aid];tr=m.deref(stc['sdr3'])[ref&65535]
    assert all(v['value']==1 for v in m.deref(tr['keys'])), 'Birth must not fade the whole mesh'
verts=m.entries('MODL')[0]['vertices'];assert verts['entries']%36==0
vertex_count=verts['entries']//36
spin=m.entries('BONE')[1]
assert m.deref(spin['name'])=='Spiral rotation'
def sequence_key(ref,si,last=False):
 stc=m.entries('STC_')[si]
 channel=dict(zip([v['value'] for v in m.deref(stc['animIds'])],[v['value'] for v in m.deref(stc['animRefs'])]))[ref['header']['animId']]
 slot={1:'sd2v',2:'sd3v',3:'sd4q',5:'sdr3'}[channel>>16]
 return m.deref(m.deref(stc[slot])[channel&65535]['keys'])[-1 if last else 0]
root=m.entries('BONE')[0]
assert m.entries('SEQS')[0]['animEndInMS']<=150
for p in particles[:2]:
 for field in ('particleSizes1','particleSizes2'):
  birth=sequence_key(p[field],0);stand_size=sequence_key(p[field],1)
  assert all(abs(birth[k]-stand_size[k]*1.6)<1e-6 for k in ('x','y','z'))
for ref in [root['location'],root['scale'],spin['rotation']]:
 end=sequence_key(ref,0,True);start=sequence_key(ref,1)
 assert all(abs(end[k]-start[k])<1e-6 for k in start), 'Birth -> Stand pose jump'
assert sequence_key(root['scale'],0)['y']<.05
for mat in m.entries('MAT_'):
 layer=m.deref(mat['diffuseLayer'])[0]
 if layer['uvOffset']['header']['animFlags']&6:
  assert sequence_key(layer['uvOffset'],0,True)==sequence_key(layer['uvOffset'],1)
stand=m.entries('STC_')[1]
channel_map=dict(zip([x['value'] for x in m.deref(stand['animIds'])],[x['value'] for x in m.deref(stand['animRefs'])]))
rot=channel_map[spin['rotation']['header']['animId']];assert rot>>16==3
track=m.deref(stand['sd4q'])[rot&65535];keys=m.deref(track['keys'])
assert len(keys)==81 and all(abs(k['x'])+abs(k['z'])<1e-6 for k in keys)
angles=[math.atan2(k['y'],k['w']) for k in keys]
rotation=2*sum(math.atan2(math.sin(b-a),math.cos(b-a)) for a,b in zip(angles,angles[1:]))
assert abs(rotation-10*math.pi)<1e-5, 'Must rotate five turns in two seconds about +Y (-900 deg/sec about forward -Y)'
assert abs(keys[-1]['w']+1)<1e-6
assert m.entries('SEQS')[1]['animEndInMS']==2000
assert abs(sum(keys[0][k]*keys[-1][k] for k in ('x','y','z','w'))+1)<1e-6, 'Stand endpoints must represent the same rotation'
block=m.blocks[verts['index']]
positions=[struct.unpack_from('<3f',m.data,block['offset']+i*36) for i in range(vertex_count)]
assert abs(min(p[1] for p in positions)+1.8)<1e-5
assert max(p[1] for p in positions)>3.4 and max(abs(p[0]) for p in positions)<.5
petal_bone=m.entries('BONE')[particles[2]['boneIndex']]
assert abs(petal_bone['location']['initValue']['y']+1.25)<1e-6
bone_indices={m.data[block['offset']+i*36+16] for i in range(vertex_count)}
assert bone_indices=={0,1}
for r in m.entries('REGN'):
 assert r['firstVertexIndex']+r['numberOfVertices']<=vertex_count
face=m.deref(m.entries('DIV_')[0]['faces'])
for r in m.entries('REGN'):
 indices=face[r['firstFaceVertexIndexIndex']:r['firstFaceVertexIndexIndex']+r['numberOfFaceVertexIndices']]
 assert all(v['value']<r['numberOfVertices'] for v in indices)
service=Service(ROOT/'output/floral-structure-check')
plan=plan_export(service,path,ROOT/'output/floral-sword-export/Assets')
assert sorted(plan['skipped'])==['cleanbeam.dds','storm_energytrail01.dds']
assert sorted(p.name for p in plan['files'])==['FloralSword_Flower_6Petal.dds','Sakura_Petals_3x3.dds','floral_sword_flight.m3']
result=dict(passed=True,referenceCount=checked,sha256=hashlib.sha256(m.data).hexdigest(),
 nativeLayersPresent=True,ribbonBooleanTrack='SDFG/FLAG',libraryDDSNotExported=plan['skipped'])
(ROOT/'output/floral-sword-structure.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))

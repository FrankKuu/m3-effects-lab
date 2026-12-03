"""Create a radial Sakura spray from the official-preview-verified Sakura M3."""
import hashlib,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.m3file import M3File,SCHEMA

def main():
 source=ROOT/'creations/Assets/effects/sakura_fall/sakura_fall.m3'
 m=M3File(source);data=bytearray(m.data)
 def put(tag,index,name,value):
  obj=m.entries(tag)[index];f=next(f for f in SCHEMA.layout(tag,obj['_version'])[0] if f['name']==name)
  pos=obj['_offset']+f['offset'];kind=f['type']
  if 'AnimationReference' in kind:
   # Retain the verified channel headers, especially the animated rate ID.
   typ,ver=SCHEMA.split_type(kind)
   for inner in SCHEMA.layout(typ,ver)[0]:
    if inner['name'] in ('initValue','nullValue'):m._pack_value(data,pos+inner['offset'],inner['type'],value)
  else:m._pack_value(data,pos,kind,value)
 fields=dict(emissionAreaType=2,emissionAreaRadius=.35,emissionAreaSize=[.7,.7,.7],
  emissionType=1,emissionSpeed1=6.,emissionSpeed2=9.,additionalFlags=11,
  emissionRate=60.,maxParticles=300,lifespan1=3.,lifespan2=4.2,
  emissionAngleX=0.,emissionAngleY=0.,emissionSpreadX=0.,emissionSpreadY=0.,
  # With mass 1: radial speed loses ~90% in 0.5 s, then downward
  # acceleration dominates, approaching a falling speed of 1.2 units/s.
  mass=1.,mass2=1.,drag=4.5,zAcceleration=-5.4,
  particleSizes1=[.32,.36,.28],particleSizes2=[.46,.5,.38],
  initialColor1=[255,255,255,230],middleColor1=[255,255,255,245],finalColor1=[255,230,245,0],
  alphaHoldTime=.2)
 for name,value in fields.items():put('PAR_',0,name,value)
 rate_id=m.entries('PAR_')[0]['emissionRate']['header']['animId'];count=0
 for stc in m.entries('STC_'):
  for aid,ref in zip(m.deref(stc['animIds']),m.deref(stc['animRefs'])):
   if aid['value']!=rate_id:continue
   assert ref['value']>>16==5
   track=m.deref(stc['sdr3'])[ref['value']&0xffff];block=m.blocks[track['keys']['index']]
   assert block['tag']=='REAL'
   for j in range(track['keys']['entries']):struct.pack_into('<f',data,block['offset']+4*j,fields['emissionRate'])
   count+=1
 assert count==len(m.entries('SEQS'))
 put('BONE',0,'location',[0,0,0])
 # Drag limits radial travel to speed/4.5; include the full falling lifetime.
 bounds=[[-5,-5,-9],[5,5,4],13.]
 put('MODL',0,'boundings',bounds)
 for i in range(len(m.entries('SEQS'))):put('SEQS',i,'boundingSphere',bounds)
 dest=ROOT/'creations/Assets/effects/sakura_spray_v2';dest.mkdir(parents=True,exist_ok=True)
 out=dest/'sakura_spray_v2.m3';out.write_bytes(data)
 r=M3File(out).inspect();assert len(r['particles'])==1 and r['materials'][0]['flags']&0x80000000
 assert r['textures']==['Assets/Textures/Sakura_Petals_3x3.dds']
 metadata=dict(name='樱花喷射 v2',source=str(source.relative_to(ROOT)),sourceSha256=hashlib.sha256(m.data).hexdigest(),
  fields=fields,emitterCenter=[0,0,0],texture='Assets/Textures/Sakura_Petals_3x3.dds',
  description='半径 0.35 的小球形区域径向喷射；初速度 6–9，约半秒快速减速后下坠，单发射器。',
  limitations='Inherits verified material and animation channel structure; this variant has not been verified in official editor/game.')
 (dest/'creation.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
 catalog_path=ROOT/'creations/catalog.json';catalog=json.loads(catalog_path.read_text(encoding='utf-8'))
 item=dict(name='樱花喷射 v2',description='高速喷出，迅速减速后缓缓下坠',path='Assets/effects/sakura_spray_v2/sakura_spray_v2.m3',
  thumbnail='Assets/effects/sakura_spray_v2/preview.png',sequence=1,time=2.2,duration=8,ground=False,
  camera=dict(yaw=.8,pitch=.32,distance=12,target=[0,0,-1.6]))
 catalog['items']=[row for row in catalog['items'] if row['path']!=item['path']]+[item]
 catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(dict(model=str(out),fields=fields),ensure_ascii=False))
if __name__=='__main__':main()

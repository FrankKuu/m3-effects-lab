"""Real WebGL verification of ApplyEnv plus the affected fireball asset."""
from pathlib import Path
import copy
exec((Path(__file__).parent/'texture_channels_view.py').read_text(encoding='utf-8').split('\nfixture=')[0])
original_inspect=service.inspect
variant={}
def inspect(path):
 r=original_inspect(path)
 if variant.get('asset'):
  if variant.get('noEnvironment'):
   for m in r['materials']:
    for l in m.get('evioLayer',[]):l['flags']=0;l['path']=''
  return r
 m=r['materials'][0];template=copy.deepcopy(m['diffuseLayer'][0])
 for key,values in m.items():
  if key.endswith('Layer') and isinstance(values,list):
   for l in values:l['flags']=0;l['path']=''
 m.update(flags=24,additionalFlags=0,blendMode=0,unknown2481ae8a=2,layerBlendType=variant.get('op',2),envConstMult=variant.get('constant',1),envDiffMult=variant.get('diffuse',0),envSpecMult=0)
 def layer(slot,color,channel=1,uv=0):
  l=copy.deepcopy(template);l.update(flags=1024,path='',colorChannelSetting=channel,fresnelType=0,uvSource=uv)
  for k,v in [('color',color),('brightness',1),('brightMult',1),('midtoneOffset',0)]:l[k]['initValue']=v;l[k]['header']['animId']=0xffffffff
  m[slot]=[l]
 layer('diffuseLayer',[64,32,16,255])
 if not variant.get('disabled'):layer('evioLayer',[128,64,32,128],variant.get('channel',1))
 if variant.get('mask'):layer('evioMaskLayer',[64,128,192,128],variant.get('maskChannel',1))
 if variant.get('unsupported'):
  l=m['evioLayer'][0];l.update(flags=0,path='environment-probe.png',uvSource=3)
  r['textureUrls']={'environment-probe.png':service.register(probe)}
 return r
service.inspect=inspect
probe=ROOT/'output/environment-probe.png';Image.new('RGBA',(2,2),(128,64,32,128)).save(probe)
cases=[dict(name='add'),dict(name='multiply',op=0),dict(name='lerp',op=3),dict(name='unsupported-op',op=1),dict(name='rgba-mask',mask=True),dict(name='rgb-mask',mask=True,maskChannel=0),dict(name='green-mask',mask=True,maskChannel=4),dict(name='lerp-mask',op=3,mask=True),dict(name='rgb-env',channel=0),dict(name='constant-gating',constant=4),dict(name='light-multipliers',constant=.5,diffuse=1),dict(name='unsupported-coordinates',unsupported=True),dict(name='disable-after-active',disabled=True)]
try:
 wait('!!window.lab');records=[]
 for variant in cases:
  command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.4))
  im=pixels();actual=im.getpixel((im.width//2,im.height//2))
  base=[64/255,32/255,16/255];env=[128/255,64/255,32/255];a=1 if variant.get('channel')==0 else 128/255
  mask=[a]*4
  if variant.get('mask'):
   ch=variant.get('maskChannel',1);mask=[64/255,128/255,192/255,128/255]
   if ch==0:mask[3]=1
   if ch==4:mask=[128/255]*4
   if ch==1:mask[:3]=[v*mask[3] for v in mask[:3]]
   mask=[v*a for v in mask]
  factor=variant.get('constant',1)+variant.get('diffuse',0) if variant.get('diffuse',0)>0 else 1
  env=[v*factor for v in env];op=variant.get('op',2)
  if variant.get('disabled') or variant.get('unsupported'):expected=base
  elif op==0:expected=[v*e*s for v,e,s in zip(base,env,mask)]
  elif op==2:expected=[v+e*s for v,e,s in zip(base,env,mask)]
  elif op==3:expected=[v*(1-mask[3])+e*mask[3] for v,e in zip(base,env)]
  else:expected=base
  expected=tuple(round(max(0,min(1,v))*255) for v in expected)
  assert max(abs(a-b) for a,b in zip(actual,expected))<=2,(variant,actual,expected)
  assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
  records.append(dict(case=variant['name'],actual=actual,expected=expected))
 images=[]
 for off in [False,True]:
  variant=dict(asset=True,noEnvironment=off)
  command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/protoss/alarak_coop_sacrifice_missile/alarak_coop_sacrifice_missile.m3'),sequence=1,time=.6,seed=42))
  command('render_preview',dict(time=.6,ground=True,camera=dict(yaw=.8,pitch=.8,distance=3,target=[0,0,0])))
  im=pixels();images.append(im)
  if not off:im.save(ROOT/('output/sacrifice-'+('packaged' if packaged else 'source')+'.png'))
  assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
  assert state()['materialRevision']=='official-geometry-visibility-20261002'
  assert state()['ribbonRevision']=='official-planar-trails-20261002'
 red=lambda im:sum(1 for r,g,b in im.get_flattened_data() if r>80 and r>g*2 and r>b*2)
 on,off=map(red,images);assert on>off+1000,(on,off)
 result=dict(passed=True,packaged=packaged,cases=records,fireballRedPixels=dict(environment=on,disabled=off),officialParityVerified=False)
 (ROOT/('output/environment-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

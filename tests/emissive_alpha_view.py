"""Verify bright translucent radiance is weighted before the LDR target clamps it."""
from pathlib import Path
import copy
exec((Path(__file__).parent/'texture_channels_view.py').read_text(encoding='utf-8').split('\nfixture=')[0])
original=service.inspect;variant={}
def inspect(path):
 r=original(path);m=r['materials'][0];template=copy.deepcopy(m['diffuseLayer'][0])
 for k,values in m.items():
  if k.endswith('Layer'):
   for l in values:l['flags']=0;l['path']=''
 m.update(flags=16|(0x40000000 if variant.get('clamp') else 0),additionalFlags=0,blendMode=variant['mode'],emisMult=variant['mult'],emisBlendType=2)
 for slot,color,channel in [('emissiveLayer',[84,178,250,255],0),('alphaMaskLayer',[255,255,255,variant['alpha']],2)]:
  l=copy.deepcopy(template);l.update(flags=1024,path='',colorChannelSetting=channel,fresnelType=0,uvSource=0)
  for k,v in [('color',color),('brightness',1),('brightMult',1),('midtoneOffset',0)]:l[k]['initValue']=v;l[k]['header']['animId']=0xffffffff
  m[slot]=[l]
 return r
service.inspect=inspect
baseline='--baseline' in sys.argv
try:
 wait('!!window.lab');records=[]
 for variant in [dict(mode=mode,mult=mult,alpha=alpha,clamp=clamp) for mode in [1,3] for mult,alpha,clamp in [(3,32,False),(1,32,False),(3,32,True),(3,0,False),(3,255,False)]]:
  command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.4))
  im=pixels();actual=im.getpixel((im.width//2,im.height//2));bg=[.035,.047,.06];a=variant['alpha']/255
  rgb=[c/255*variant['mult'] for c in [84,178,250]]
  if variant['clamp']:rgb=[min(1,c) for c in rgb]
  expected=[round(min(1,c*a+b*(1-a if variant['mode']==1 else 1))*255) for c,b in zip(rgb,bg)]
  if not baseline:assert max(abs(x-y) for x,y in zip(actual,expected))<=2,(variant,actual,expected)
  assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
  records.append(dict(**variant,actual=actual,expected=expected))
 result=dict(passed=not baseline,baseline=baseline,packaged=packaged,cases=records)
 (ROOT/('output/emissive-alpha-'+('baseline' if baseline else 'packaged' if packaged else 'source')+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

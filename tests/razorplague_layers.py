"""Diagnostic layer isolation, without modifying the source model."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
import copy
from PIL import ImageDraw
original_inspect=service.inspect
variant=-1
def inspect(path):
 r=copy.deepcopy(original_inspect(path))
 for i,p in enumerate(r['particles']):
  if i!=variant:p['emissionRate']=0;p['partEmit']=0
 if variant!=-1:
  # Material reference 6 belongs only to the mesh.
  m=r['materials'][5]
  for key in ('diffuseLayer','emissiveLayer','emissive2Layer'):
   for layer in m.get(key,[]):layer['brightMult']=0;layer['brightness']=0
 return r
service.inspect=inspect
try:
 wait("!!window.lab&&typeof testTick==='function'")
 path=ROOT/'reference-library/Assets/effects/zerg/razorplague/razorplague.m3'
 out=Image.new('RGB',(1200,900));draw=ImageDraw.Draw(out)
 for n,variant in enumerate([-1,0,1,2,3,4,5,6,7]):
  command('open_model',dict(path=str(path),sequence=0,time=2))
  command('render_preview',dict(time=2,ground=False,camera=dict(yaw=.8,pitch=1.2,distance=14,target=[0,0,1])))
  im=pixels();im.thumbnail((400,275));x=n%3*400;y=n//3*300
  out.paste(im,(x,y+25));draw.text((x+10,y+5),'Mesh' if variant<0 else 'PAR '+str(variant),fill='white')
 out.save(ROOT/'output/razorplague-layers.png')
finally:
 view.close();service.stop()

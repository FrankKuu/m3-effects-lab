"""Render authored constant-layer M3 fixtures and compare GPU pixels to official formulas."""
import json,subprocess,sys,time
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.m3file import M3File

def main():
 exe=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
 stamp=str(time.time_ns());folder=ROOT/'output'/('material-fixtures-'+stamp);folder.mkdir()
 source=ROOT/'examples/WhiteBox.m3';m=M3File(source);r=m.inspect();mat=r['materials'][0]
 indexes={key:next(i for i,l in enumerate(r['layers']) if l['_block']==m.entries('MAT_')[0][key]['index']) for key in ['diffuseLayer','emissiveLayer','emissive2Layer','alphaMaskLayer','alphaMask2Layer']}
 sat=lambda x:max(0,min(1,x))
 base=[51,102,153,128];alpha=128/255
 # Each expected center RGB is derived independently from the documented shader equations.
 cases=[
  ('rgba_diffuse',{'diffuseLayer':{'colorChannelSetting':1}},[x/255*alpha for x in base[:3]],{}),
  ('rgb_diffuse',{'diffuseLayer':{'colorChannelSetting':0}},[.2,.4,.6],{}),
  ('invert_rgba',{'diffuseLayer':{'flags':0x410}},[(1-x/255)*(1-alpha) for x in base[:3]],{}),
  ('brightness_is_alpha',{'diffuseLayer':{'brightness':.25}},[x/255*alpha*.25 for x in base[:3]],{}),
  ('multiply_add_rgba',{'diffuseLayer':{'flags':0x4e0,'brightMult':2.,'midtoneOffset':-.2}},[sat(x/255*2-.2)*sat(alpha*2-.2) for x in base[:3]],{}),
  ('emissive_accumulator',{'diffuseLayer':{'colorChannelSetting':0},'emissiveLayer':{'flags':0x400,'colorChannelSetting':0,'color':[51,0,0,255]},'emissive2Layer':{'flags':0x400,'colorChannelSetting':0,'color':[128,255,255,255]}},[.2+.2*(128/255)*2,.4,.6],{'emisBlendType':2,'emisMode':0,'emisMult':2.}),
  ('alpha_masks_cutout',{'diffuseLayer':{'colorChannelSetting':0},'alphaMaskLayer':{'flags':0x400,'colorChannelSetting':1,'color':[255,255,255,128]},'alphaMask2Layer':{'flags':0x400,'colorChannelSetting':2,'color':[255,255,255,128]}},[9/255,12/255,15/255],{'cutoutThresh':100}),
  ('fresnel_bias',{'diffuseLayer':{'colorChannelSetting':0,'fresnelType':1,'fresnelMin':.5,'fresnelMaxOffset':0.}},[.2*.25,.4*.25,.6*.25],{}),
 ]
 records=[]
 for name,changes,expected,matChanges in cases:
  first=folder/(name+'-base.m3');final=folder/(name+'.m3')
  m.patch_particles([{'index':0,'fields':{'flags':24,'additionalFlags':0,'blendMode':0,'specMult':0,'unknown2481ae8a':2,**matChanges}}],first,tag='MAT_')
  # Base layer is a constant RGBA; other fixture layers are disabled unless explicitly enabled.
  edits=[]
  for key,idx in indexes.items():
   fields={'flags':0,'fresnelType':0,'brightMult':1.,'midtoneOffset':0.,'brightness':1.}
   if key=='diffuseLayer':fields.update(flags=0x400,color=base,colorChannelSetting=1)
   fields.update(changes.get(key,{}));edits.append({'index':idx,'fields':fields})
  M3File(first).patch_particles(edits,final,tag='LAYR')
  command=([str(exe)] if exe else [sys.executable,'-B',str(ROOT/'launcher.py')])+[str(final),'--render',f'material-{name}-{stamp}.png','--diagnostics']
  run=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',timeout=90,cwd=ROOT)
  assert run.returncode==0,run.stdout+run.stderr
  result=json.loads(run.stdout);assert result['diagnostics']['webglError']==0,result
  im=Image.open(result['path']).convert('RGB');actual=im.getpixel((im.width//2,im.height//2));target=[round(x*255) for x in expected]
  error=max(abs(a-b) for a,b in zip(actual,target));assert error<=3,(name,actual,target,result['path'])
  records.append({'case':name,'actual':actual,'expected':target,'maxError':error,'image':result['path']});print(name,actual,target,flush=True)
 report={'passed':True,'officialParityVerified':False,'method':'GPU center pixels from authored M3 fixtures; unlit materials isolate shader formulas','exe':str(exe) if exe else None,'records':records}
 path=ROOT/'output'/('material-pixels-exe.json' if exe else 'material-pixels-source.json');path.write_text(json.dumps(report,indent=2),encoding='utf-8');print(path)
if __name__=='__main__':main()

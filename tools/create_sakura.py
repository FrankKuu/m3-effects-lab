"""Reproducible authored M3 derived from the golden lightning reference."""
from pathlib import Path
import io,json,math,struct,sys,hashlib
import numpy as np
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.m3file import M3File,SCHEMA

def main_petal_mask(alpha,frame):
 # Each source cell contains one large central petal and disconnected smaller
 # background petals. Keep the largest connected silhouette, with a soft
 # margin so the supplied motion-blurred edge is not cut to a hard outline.
 h,w=alpha.shape
 # Two source frames have blurred background petals touching the main
 # silhouette. Separate those at the clear margin before component selection.
 isolated=alpha.copy()
 if frame==0:isolated[:,:round(w*.35)]=0
 if frame==4:
  isolated[:,:round(w*.235)]=0
  isolated[:round(h*.275),:]=0
 pending=isolated>.04;largest=[]
 for y,x in np.argwhere(pending):
  if not pending[y,x]:continue
  stack=[(int(y),int(x))];pending[y,x]=False;component=[]
  while stack:
   yy,xx=stack.pop();component.append((yy,xx))
   for ny,nx in ((yy-1,xx),(yy+1,xx),(yy,xx-1),(yy,xx+1)):
    if 0<=ny<h and 0<=nx<w and pending[ny,nx]:
     pending[ny,nx]=False;stack.append((ny,nx))
  if len(component)>len(largest):largest=component
 mask=np.zeros((h,w),dtype='uint8')
 for y,x in largest:mask[y,x]=255
 result=np.asarray(Image.fromarray(mask).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1)),dtype=np.float32)/255
 # Soft separation mask also prevents dilation from recovering the removed tip.
 if frame==0:result*=np.clip((np.arange(w)[None,:]-w*.35)/3,0,1)
 if frame==4:
  result*=np.clip((np.arange(w)[None,:]-w*.235)/3,0,1)
  result*=np.clip((np.arange(h)[:,None]-h*.275)/3,0,1)
  edge=w*(.235+np.maximum(0,np.arange(h)[:,None]/h-.38)*.2)
  result*=np.clip((np.arange(w)[None,:]-edge)/3,0,1)
 return result

def main():
 source=Path(sys.argv[1])
 dest=ROOT/'creations/Assets/effects/sakura_fall';dest.mkdir(parents=True,exist_ok=True)
 textures=ROOT/'creations/Assets/Textures';textures.mkdir(parents=True,exist_ok=True)
 # Crop separators independently, preserve frame aspect, and unmatte the
 # supplied black-background sheet into straight-alpha pink petals.
 original=Image.open(source).convert('RGB');atlas=Image.new('RGBA',(512,512))
 for row in range(3):
  for col in range(3):
   box=(round(col*original.width/3)+5,round(row*original.height/3)+5,round((col+1)*original.width/3)-5,round((row+1)*original.height/3)-5)
   rgb=np.asarray(original.crop(box),dtype=np.float32)/255
   alpha=np.clip((rgb.max(axis=2)-.018)/.982,0,1)
   color=np.clip(rgb/np.maximum(alpha[:,:,None],1/255),0,1)
   alpha*=main_petal_mask(alpha,row*3+col)
   rgba=np.dstack((color,alpha));frame=Image.fromarray(np.round(rgba*255).astype('uint8'))
   frame.thumbnail((158,158),Image.Resampling.LANCZOS)
   x0=round(col*512/3);x1=round((col+1)*512/3);y0=round(row*512/3);y1=round((row+1)*512/3)
   atlas.paste(frame,(x0+(x1-x0-frame.width)//2,y0+(y1-y0-frame.height)//2))
 atlas.save(dest/'sakura_atlas_preview.png')
 # BC3 / DXT5 preserves smooth alpha; include a full mip chain.
 chunks=[];im=atlas
 while True:
  buf=io.BytesIO();im.save(buf,format='DDS',pixel_format='DXT5');chunks.append(buf.getvalue())
  if im.width==1:break
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
 header=bytearray(chunks[0][:128]);struct.pack_into('<I',header,8,struct.unpack_from('<I',header,8)[0]|0x20000)
 struct.pack_into('<I',header,20,len(chunks[0])-128);struct.pack_into('<I',header,28,len(chunks));struct.pack_into('<I',header,108,0x401008)
 dds=textures/'Sakura_Petals_3x3.dds';dds.write_bytes(header+b''.join(x[128:] for x in chunks))
 template=next((ROOT/'reference-library').rglob('adept_collection_purifier_ricochetglaive_debuff.m3'))
 m=M3File(template);data=bytearray(m.data)
 def setfield(tag,index,name,value):
  obj=m.entries(tag)[index];f=next(f for f in SCHEMA.layout(tag,obj['_version'])[0] if f['name']==name)
  pos=obj['_offset']+f['offset'];kind=f['type']
  if 'AnimationReference' in kind:
   typ,ver=SCHEMA.split_type(kind);fields={f['name']:f for f in SCHEMA.layout(typ,ver)[0]}
   # Keep the template's sequence-bound rate channel. Clearing this reference
   # while retaining its STC/STS tracks suppresses emission in official preview.
   # Other static fields passed the isolated official-editor comparison.
   if not (tag=='PAR_' and name=='emissionRate'):
    struct.pack_into('<HHI',data,pos,0,0,0xffffffff)
   for key in ('initValue','nullValue'):
    inner=fields[key];m._pack_value(data,pos+inner['offset'],inner['type'],value)
  elif kind=='Reference':struct.pack_into('<III',data,pos,*value)
  else:m._pack_value(data,pos,kind,value)
 fields=dict(additionalFlags=11,emissionRate=18.,partEmit=0,maxParticles=220,
  emissionAreaType=4,emissionAreaSize=[0,0,1.8],emissionAreaRadius=3.,emissionType=0,
  emissionAngleX=180.,emissionAngleY=0.,emissionSpreadX=.16,emissionSpreadY=.16,
  emissionSpeed1=.65,emissionSpeed2=1.0,lifespan1=6.,lifespan2=8.,zAcceleration=-.055,
  drag=.035,particleType=0,flags=1,rotationFlags=0,
  particleSizes1=[.24,.27,.23],particleSizes2=[.4,.44,.35],randomizeWithParticleSizes2=1,
  rotationValues1=[-.8,.1,1.2],rotationValues2=[2.5,1.1,-.6],randomizeWithRotationValues2=1,
  initialColor1=[255,255,255,0],middleColor1=[255,255,255,245],finalColor1=[255,230,245,0],randomizeWithColor2=0,
  sizeAnimationMiddle=.5,colorAnimationMiddle=.5,alphaAnimationMiddle=.5,rotationAnimationMiddle=.5,
  sizeHoldTime=0.,colorHoldTime=0.,alphaHoldTime=.3,rotationHoldTime=0.,colorSmoothingType=3,sizeSmoothingType=0,rotationSmoothingType=0,
  numberOfColumns=3,numberOfRows=3,columnWidth=1/3,rowHeight=1/3,
  phase1StartImageIndex=0,phase1EndImageIndex=8,phase2StartImageIndex=8,phase2EndImageIndex=8,relativePhase1Length=.85)
 for key,value in fields.items():setfield('PAR_',0,key,value)
 # Update only tracks actually referenced by this emitter's rate animId;
 # unrelated float animation channels must remain unchanged.
 rate_id=m.entries('PAR_')[0]['emissionRate']['header']['animId'];rate_tracks=0
 for stc in m.entries('STC_'):
  for aid,ref in zip(m.deref(stc['animIds']),m.deref(stc['animRefs'])):
   if aid['value']!=rate_id:continue
   kind,index=ref['value']>>16,ref['value']&0xffff
   assert kind==5,'Emission rate must reference SDR3'
   track=m.deref(stc['sdr3'])[index];block=m.blocks[track['keys']['index']]
   assert block['tag']=='REAL'
   for j in range(track['keys']['entries']):struct.pack_into('<f',data,block['offset']+4*j,fields['emissionRate'])
   rate_tracks+=1
 assert rate_tracks==len(m.entries('SEQS')),'Each template sequence must carry the authored rate'
 setfield('BONE',0,'location',[0,0,5.2]);setfield('BONE',0,'rotation',[0,0,0,1]);setfield('BONE',0,'scale',[1,1,1])
 # Expand authored culling bounds beyond the original tiny lightning burst.
 bounds=[[-4,-4,-4],[4,4,7],8.]
 setfield('MODL',0,'boundings',bounds)
 for i in range(len(m.entries('SEQS'))):setfield('SEQS',i,'boundingSphere',bounds)
 # Visible, two-sided, unshaded, without cast/received shadows. Official
 # 1c11fc0 skips visible drawing when geometryVisible (bit 31) is clear.
 for key,value in dict(blendMode=1,flags=0x800000b8,additionalFlags=12,emisMult=1.).items():setfield('MAT_',0,key,value)
 # Append the new texture string and rebuild the block index without moving
 # any original payload. References continue to address stable block indices.
 texture=b'Assets/Textures/Sakura_Petals_3x3.dds\0';string_index=len(m.blocks)
 layers=m.entries('LAYR');mat=m.entries('MAT_')[0]
 for slot,channel in [('diffuseLayer',0),('alphaMaskLayer',2)]:
  block=mat[slot]['index'];idx=next(i for i,l in enumerate(layers) if l['_block']==block)
  for key,value in dict(imagePath=(len(texture),string_index,0),flags=0,uvSource=6,colorChannelSetting=channel,
    brightness=1.,brightMult=1.,midtoneOffset=0.,uvOffset=[0,0],uvAngle=[0,0,0],uvTiling=[1,1]).items():setfield('LAYR',idx,key,value)
 data.extend(bytes((-len(data))%16));offset=len(data);data.extend(texture);data.extend(bytes((-len(data))%16))
 index_offset=len(data)
 for b in m.blocks+[dict(tag='CHAR',offset=offset,entries=len(texture),version=0)]:data.extend(struct.pack('<4sIII',b['tag'][::-1].encode(),b['offset'],b['entries'],b['version']))
 struct.pack_into('<II',data,4,index_offset,len(m.blocks)+1)
 out=dest/'sakura_fall.m3';out.write_bytes(data)
 report=M3File(out).inspect();assert report['textures']==[texture[:-1].decode()]
 with Image.open(dds) as check:assert check.size==(512,512) and check.mode=='RGBA'
 metadata=dict(template=str(template.relative_to(ROOT)),templateSha256=hashlib.sha256(m.data).hexdigest(),sourceImageSha256=hashlib.sha256(source.read_bytes()).hexdigest(),texture=dict(size=[512,512],format='DXT5 / BC3',frames=[3,3],mipLevels=len(chunks)),fields=fields,emitterCenter=[0,0,5.2],officialValidation='Visible petals verified in SC2 editor Stand playback; see docs/SAKURA_OFFICIAL_VALIDATION.md.',limitations='Game runtime and full visual parity have not been verified.')
 (dest/'creation.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
 catalog=dict(items=[dict(name='樱花飘落',description='粉色花瓣从圆柱区域缓缓飘落',path='Assets/effects/sakura_fall/sakura_fall.m3',thumbnail='Assets/effects/sakura_fall/preview.png',sequence=1,time=5.,duration=16,camera=dict(yaw=.8,pitch=.32,distance=13,target=[0,0,2.7]))])
 catalog_path=ROOT/'creations/catalog.json'
 if catalog_path.exists():
  previous=json.loads(catalog_path.read_text(encoding='utf-8'))
  catalog['items']+= [row for row in previous['items'] if row['path']!=catalog['items'][0]['path']]
 catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(dict(model=str(out),dds=str(dds),bytes=dds.stat().st_size)))
if __name__=='__main__':main()

"""Generate isolated one-factor official-editor diagnostic models, never edit sources."""
import json,struct,sys
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.m3file import M3File,SCHEMA

def main():
 original=M3File(next((ROOT/'reference-library').rglob('adept_collection_purifier_ricochetglaive_debuff.m3')))
 model=M3File(ROOT/'creations/Assets/effects/sakura_fall/sakura_fall.m3')
 stage2='--stage2' in sys.argv
 folder=ROOT/('output/sakura-diagnosis/stage2' if stage2 else 'output/sakura-diagnosis');folder.mkdir(parents=True,exist_ok=True)
 def field(data,tag,index,key,value):
  obj=model.entries(tag)[index];f=next(f for f in SCHEMA.layout(tag,obj['_version'])[0] if f['name']==key)
  pos=obj['_offset']+f['offset'];kind=f['type']
  if 'AnimationReference' in kind:
   typ,ver=SCHEMA.split_type(kind)
   for inner in SCHEMA.layout(typ,ver)[0]:
    if inner['name'] in ('initValue','nullValue'):model._pack_value(data,pos+inner['offset'],inner['type'],value)
  else:model._pack_value(data,pos,kind,value)
 variants=[]
 names=['rate_track','preserved_headers','flipbook_layers','gold_headers'] if stage2 else ['original','current','opaque_age','particle_flags','unique_headers','gold_material','cylinder_size','gpu_path','original_headers']
 for name in names:
  data=bytearray(original.data if name=='original' else model.data)
  if name=='opaque_age':
   for key in ['initialColor1','middleColor1','finalColor1']:field(data,'PAR_',0,key,[255,255,255,255])
  if name=='particle_flags':field(data,'PAR_',0,'flags',original.entries('PAR_')[0]['flags'])
  if name=='gold_material':
   for tag in ['MAT_','LAYR']:
    for obj in original.entries(tag):
     start=obj['_offset'];size=SCHEMA.layout(tag,obj['_version'])[1];data[start:start+size]=original.data[start:start+size]
  if name=='cylinder_size':field(data,'PAR_',0,'emissionAreaSize',[6,6,1.8])
  if name=='gpu_path':
   field(data,'PAR_',0,'flags',0);field(data,'PAR_',0,'drag',0.)
  if name in ('unique_headers','original_headers'):
   counter=0
   for tag in ['PAR_','BONE','LAYR']:
    for obj,old in zip(model.entries(tag),original.entries(tag)):
     for f in SCHEMA.layout(tag,obj['_version'])[0]:
      value=obj[f['name']]
      if isinstance(value,dict) and value.get('header',{}).get('animId')==0xffffffff:
       counter+=1;header=old[f['name']]['header'];pos=obj['_offset']+f['offset']
       struct.pack_into('<HHI',data,pos,header['interpolationType'],0,0x70000000+counter)
       if name=='original_headers':struct.pack_into('<I',data,pos+4,header['animId'])
  if stage2:
   for tag in ['PAR_','BONE','LAYR']:
    for obj,old in zip(model.entries(tag),original.entries(tag)):
     for f in SCHEMA.layout(tag,obj['_version'])[0]:
      value=obj[f['name']];pos=obj['_offset']+f['offset']
      if isinstance(value,dict) and value.get('header',{}).get('animId')==0xffffffff:
       if name!='rate_track' or (tag=='PAR_' and f['name']=='emissionRate'):
        data[pos:pos+8]=original.data[pos:pos+8]
   for track in original.entries('SDR3'):
    block=original.blocks[track['keys']['index']]
    for j in range(track['keys']['entries']):struct.pack_into('<f',data,block['offset']+4*j,18.)
   if name=='flipbook_layers':
    for index in [0,8]:field(data,'LAYR',index,'flags',0x100)
   if name=='gold_headers':
    for tag in ['MAT_','LAYR']:
     for obj in original.entries(tag):
      start=obj['_offset'];size=SCHEMA.layout(tag,obj['_version'])[1];data[start:start+size]=original.data[start:start+size]
  path=folder/(name+'.m3');path.write_bytes(data)
  M3File(path).inspect();variants.append(path)
 scene=ET.Element('CutsceneState',cutsceneVersion='1.200000')
 for i,path in enumerate(variants):
  pos=[(i%2-.5)*8,(i//2-.5)*8,0] if stage2 else [(i%3-1)*7,(i//3-1)*7,5 if i==0 else 0]
  actor=ET.SubElement(scene,'CCutsceneNodeActor',guid=str(i*4+1),name=path.stem,modelPath=str(path),fromArchive='0',position=','.join(map(str,pos)))
  ET.SubElement(actor,'CCutsceneElementObject',guid=str(i*4+2),duration='60000',lockedToEnd='1')
  layer=ET.SubElement(actor,'CCutsceneNodeAnimLayer',guid=str(i*4+3),name='Animation')
  ET.SubElement(layer,'CCutsceneElementAnim',guid=str(i*4+4),duration='60000',lockedToEnd='1',anim='Stand',originalDuration='1000')
 out=folder/'diagnosis.SC2Cutscene';ET.ElementTree(scene).write(out,encoding='utf-8',xml_declaration=True)
 print(json.dumps({'scene':str(out),'models':[str(p) for p in variants]}))
if __name__=='__main__':main()

"""Separate serialized material flags from native texture resolution."""
import json,struct,sys
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.m3file import M3File,SCHEMA
original=M3File(next((ROOT/'reference-library').rglob('adept_collection_purifier_ricochetglaive_debuff.m3')))
model=M3File(ROOT/'output/sakura-diagnosis/stage2/preserved_headers.m3')
folder=ROOT/'output/sakura-diagnosis/stage3';folder.mkdir(parents=True,exist_ok=True)
def put(data,tag,index,key,value):
 obj=model.entries(tag)[index];f=next(f for f in SCHEMA.layout(tag,obj['_version'])[0] if f['name']==key)
 pos=obj['_offset']+f['offset']
 if f['type']=='Reference':struct.pack_into('<III',data,pos,value['entries'],value['index'],value['flags'])
 else:model._pack_value(data,pos,f['type'],value)
def absolute(data):
 raw=str(ROOT/'creations/Assets/Textures/Sakura_Petals_3x3.dds').encode()+b'\0'
 data.extend(bytes((-len(data))%16));offset=len(data);data.extend(raw);data.extend(bytes((-len(data))%16))
 table=len(data);blocks=model.blocks+[dict(tag='CHAR',offset=offset,entries=len(raw),version=0)]
 for b in blocks:data.extend(struct.pack('<4sIII',b['tag'][::-1].encode(),b['offset'],b['entries'],b['version']))
 struct.pack_into('<II',data,4,table,len(blocks))
 for i in [0,8]:put(data,'LAYR',i,'imagePath',dict(entries=len(raw),index=len(blocks)-1,flags=0))
names=['gold_texture','template_flags','template_layers','absolute_texture']
scene=ET.Element('CutsceneState',cutsceneVersion='1.200000')
for i,name in enumerate(names):
 data=bytearray(model.data)
 if name=='gold_texture':
  for j in [0,8]:put(data,'LAYR',j,'imagePath',original.entries('LAYR')[0]['imagePath'])
 if name=='template_flags':put(data,'MAT_',0,'flags',original.entries('MAT_')[0]['flags']|8)
 if name=='template_layers':
  for j in [0,8]:
   obj=model.entries('LAYR')[j];start=obj['_offset'];size=SCHEMA.layout('LAYR',obj['_version'])[1]
   source=original.entries('LAYR')[0]['_offset'];data[start:start+size]=original.data[source:source+size]
   put(data,'LAYR',j,'imagePath',model.entries('LAYR')[0]['imagePath'])
   put(data,'LAYR',j,'colorChannelSetting',2 if j==8 else 0)
 if name=='absolute_texture':absolute(data)
 path=folder/(name+'.m3');path.write_bytes(data);M3File(path).inspect()
 actor=ET.SubElement(scene,'CCutsceneNodeActor',guid=str(i*4+1),name=name,modelPath=str(path),fromArchive='0',position=f'{(i%2-.5)*8},{(i//2-.5)*8},0')
 ET.SubElement(actor,'CCutsceneElementObject',guid=str(i*4+2),duration='60000',lockedToEnd='1')
 layer=ET.SubElement(actor,'CCutsceneNodeAnimLayer',guid=str(i*4+3),name='Animation')
 ET.SubElement(layer,'CCutsceneElementAnim',guid=str(i*4+4),duration='60000',lockedToEnd='1',anim='Stand',originalDuration='1000')
out=folder/'diagnosis.SC2Cutscene';ET.ElementTree(scene).write(out,encoding='utf-8',xml_declaration=True)
print(json.dumps({'scene':str(out),'variants':names}))

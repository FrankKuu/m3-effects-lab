"""Separate rate-track lookup from other animation headers in official preview."""
import struct,sys,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app.m3file import M3File,SCHEMA
from app.native_engine import Channel
old=M3File(next((ROOT/'reference-library').rglob('adept_collection_purifier_ricochetglaive_debuff.m3')))
m=M3File(ROOT/'output/sakura-diagnosis/stage4/only_visible.m3')
folder=ROOT/'output/sakura-diagnosis/stage5';folder.mkdir(exist_ok=True)
scene=ET.Element('CutsceneState',cutsceneVersion='1.200000')
for i,name in enumerate(['rate_only','other_headers','unique_headers','interpolation_only']):
 data=bytearray(m.data);counter=0
 for tag in ['PAR_','BONE','LAYR']:
  for obj,original in zip(m.entries(tag),old.entries(tag)):
   for f in SCHEMA.layout(tag,obj['_version'])[0]:
    v=obj[f['name']];pos=obj['_offset']+f['offset']
    if not isinstance(v,dict) or v.get('header',{}).get('animId')!=0xffffffff:continue
    counter+=1;israte=tag=='PAR_' and f['name']=='emissionRate'
    if name=='rate_only' and israte or name=='other_headers' and not israte:data[pos:pos+8]=old.data[pos:pos+8]
    if name in ['unique_headers','interpolation_only']:
     struct.pack_into('<HHI',data,pos,original[f['name']]['header']['interpolationType'],0,0x71000000+counter if name=='unique_headers' else 0xffffffff)
 if name=='rate_only':
  for track in old.entries('SDR3'):
   block=old.blocks[track['keys']['index']]
   for j in range(track['keys']['entries']):struct.pack_into('<f',data,block['offset']+4*j,18.)
 path=folder/(name+'.m3');path.write_bytes(data)
 actor=ET.SubElement(scene,'CCutsceneNodeActor',guid=str(i*4+1),name=name,modelPath=str(path),fromArchive='0',position=f'{(i%2-.5)*8},{(i//2-.5)*8},0')
 ET.SubElement(actor,'CCutsceneElementObject',guid=str(i*4+2),duration='60000',lockedToEnd='1')
 layer=ET.SubElement(actor,'CCutsceneNodeAnimLayer',guid=str(i*4+3),name='Animation')
 ET.SubElement(layer,'CCutsceneElementAnim',guid=str(i*4+4),duration='60000',lockedToEnd='1',anim='Stand',originalDuration='1000')
out=folder/'diagnosis.SC2Cutscene';ET.ElementTree(scene).write(out,encoding='utf-8',xml_declaration=True)
Channel().send(2,out);print(out)

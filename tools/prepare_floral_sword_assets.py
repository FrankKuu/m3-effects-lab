"""Prepare the flight-effect design assets; preserve AI originals and library DDS."""
import hashlib,io,json,struct
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'designs/floral_sword_flight'
FLOWER=DEST/'generated/gpt-image-2.5-flare-20261002-185827-01-eb7b32.png'
CONCEPT=DEST/'generated/gpt-image-2.5-flare-20261002-185359-01-7708c7.png'

def bc3(image,path):
 chunks=[];im=image
 while True:
  stream=io.BytesIO();im.save(stream,format='DDS',pixel_format='DXT5');chunks.append(stream.getvalue())
  if im.width==1 and im.height==1:break
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
 header=bytearray(chunks[0][:128]);struct.pack_into('<I',header,8,struct.unpack_from('<I',header,8)[0]|0x20000)
 struct.pack_into('<I',header,20,len(chunks[0])-128);struct.pack_into('<I',header,28,len(chunks));struct.pack_into('<I',header,108,0x401008)
 path.write_bytes(header+b''.join(c[128:] for c in chunks))

def main():
 assets=DEST/'assets';assets.mkdir(parents=True,exist_ok=True)
 raw=Image.open(FLOWER).convert('RGBA')
 # The API returned genuine alpha. Preserve it; do not infer alpha from RGB.
 assert raw.getchannel('A').getextrema()==(0,255)
 mask=raw.getchannel('A').point(lambda a:255 if a>8 else 0);box=mask.getbbox();assert box
 flower=raw.crop(box);flower.thumbnail((392,392),Image.Resampling.LANCZOS)
 atlas=Image.new('RGBA',(512,512));atlas.paste(flower,((512-flower.width)//2,(512-flower.height)//2))
 atlas.save(assets/'FloralSword_Flower_6Petal.png');dds=assets/'FloralSword_Flower_6Petal.dds';bc3(atlas,dds)
 check=Image.open(dds).convert('RGBA');assert check.size==(512,512) and check.getchannel('A').getextrema()==(0,255)
 assert all(check.getpixel(p)[3]==0 for p in [(0,0),(511,0),(0,511),(511,511)])
 records=[
  ('blade_core','reference-library/Assets/textures/cleanbeam.dds','RGB additive with animated vertex alpha; tapered mesh supplies the blade outline.','library'),
  ('flowing_filaments','reference-library/Assets/textures/storm_energytrail01.dds','RGB additive with animated vertex alpha; UV V along the ribbon, U across.','library'),
  ('soft_glow','reference-library/Assets/textures/glow_blue3.dds','Low-intensity additive; optional, keep blue halo faint.','library'),
  ('six_petal_flower',str(dds.relative_to(ROOT)).replace('\\','/'),'Straight alpha main layer, restrained additive emissive overlay.','new'),
  ('pink_petals','creations/Assets/Textures/Sakura_Petals_3x3.dds','Straight alpha, 3x3 flipbook, single isolated petal per cell.','creation')]
 manifest=dict(stage='Design and asset selection; no final M3 produced by this script',concept=str(CONCEPT.relative_to(ROOT)),
  requestedFlowerSize=[1024,1024],returnedFlowerSize=list(raw.size),preparedFlowerSize=[512,512],items=[])
 for role,relative,usage,origin in records:
  path=ROOT/relative;im=Image.open(path)
  manifest['items'].append(dict(role=role,path=relative,source=origin,usage=usage,size=list(im.size),alphaRange=im.convert('RGBA').getchannel('A').getextrema(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),exportDDS=origin!='library'))
 (DEST/'materials.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 # Review board displays the actual selected DDS pixels, never the concept crop.
 board=Image.new('RGB',(1500,420),(13,23,33));draw=ImageDraw.Draw(board);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
 for i,rec in enumerate(manifest['items']):
  image=Image.open(ROOT/rec['path']).convert('RGBA');image.thumbnail((270,282),Image.Resampling.LANCZOS)
  left=i*300+(300-image.width)//2;top=20+(282-image.height)//2
  if rec['source']=='library':board.paste(image.convert('RGB'),(left,top))
  else:board.paste(image,(left,top),image)
  draw.text((i*300+12,325),rec['role'],fill='#ddf4f4',font=font)
  filename=Path(rec['path']).name
  draw.text((i*300+12,351),filename,fill='#96adbc',font=font)
  draw.text((i*300+12,377),f"{rec['size'][0]} x {rec['size'][1]} / {rec['source']}",fill='#96adbc',font=font)
 board.save(DEST/'selected-materials.png')
 print(json.dumps(dict(dds=str(dds),materials=len(records),returnedFlowerSize=list(raw.size),preparedFlowerSize=[512,512])))
if __name__=='__main__':main()

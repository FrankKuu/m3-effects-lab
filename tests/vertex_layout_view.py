"""Verify global UV motion across local loops and packed displacement alpha in Qt WebGL."""
import base64,io,json,math,os,subprocess,sys,time
from PIL import Image,ImageChops
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-logging --no-first-run --enable-webgl'
from PySide6.QtCore import QUrl,Qt,QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from app.service import Service
import app.service as service_module
packaged='--packaged' in sys.argv
if packaged:service_module.ROOT=ROOT/'dist/M3EffectsLab/_internal'
app=QApplication([]);service=Service(ROOT/'output/vertex-layout-test-session');service.start()
view=QWebEngineView();profile=QWebEngineProfile(app);page=QWebEnginePage(profile,view);view.setPage(page)
view.resize(1500,1100);view.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen,True);view.show()
view.load(QUrl(f'http://127.0.0.1:{service.port}/?token={service.token}'))
def js(code):
 output=[];page.runJavaScript(code,output.append);end=time.monotonic()+10
 while not output and time.monotonic()<end:app.processEvents();time.sleep(.01)
 assert output,'JavaScript timeout'
 return output[0]
def wait(code):
 end=time.monotonic()+60
 while time.monotonic()<end:
  if js(code):return
  app.processEvents();time.sleep(.02)
 raise AssertionError('Timed out: '+code)
def command(action,args):
 js('window.testReply=null;window.lab.command('+json.dumps(action)+','+json.dumps(args)+').then(x=>window.testReply={value:x},e=>window.testReply={error:String(e)})')
 wait('window.testReply!==null');reply=json.loads(js('JSON.stringify(window.testReply)'));assert 'error' not in reply,reply
 return reply['value']
def pump(seconds):
 end=time.monotonic()+seconds
 while time.monotonic()<end:app.processEvents();time.sleep(.01)

def pixels():
 raw=js("document.getElementById('canvas').toDataURL('image/png')")
 return Image.open(io.BytesIO(base64.b64decode(raw.split(',')[1]))).convert('RGB')

def state():return json.loads(js('JSON.stringify(window.lab.state())'))

def toggle():
 rect=json.loads(js("JSON.stringify((()=>{const r=document.getElementById('ground').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})())"))
 QTest.mouseClick(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(round(rect[0]),round(rect[1])))
 pump(.1)



from app.m3file import M3File
import struct
model=ROOT/'reference-library/Assets/effects/protoss/amonshard_blue_aoe_missile/amonshard_blue_aoe_missile.m3'
m=M3File(model);mod=m.entries('MODL')[0];raw_start=m.blocks[mod['vertices']['index']]['offset'];raw_size=mod['vertices']['entries']
assert raw_size==213*40
points=[struct.unpack_from('<3f',m.data,raw_start+i*40) for i in range(213)]
# Copies with constant BGRA isolate the actual mesh color attribute in the GPU.
fixtures={}
for name,color in [('red',bytes([0,0,255,255])),('blue',bytes([255,0,0,255])),('transparent',bytes([255,255,255,0]))]:
 raw=bytearray(m.data)
 for i in range(213):raw[raw_start+i*40+24:raw_start+i*40+28]=color
 path=service.output/(name+'.m3');path.write_bytes(raw);fixtures[name]=path
original_inspect=service.inspect;variant='normal'
def inspect(path):
 r=original_inspect(path)
 if variant!='normal':
  r['modelUrl']=service.register(fixtures[variant])
  for mat in r['materials']:
   mat['additionalFlags']=12;mat['flags']=24;mat['blendMode']=1
   for key,val in list(mat.items()):
    if key.endswith('Layer') and isinstance(val,list):mat[key]=[]
   mat['diffuseLayer']=[dict(flags=0x400,color=dict(red=255,green=255,blue=255,alpha=255),colorChannelSetting=1)]
 return r
service.inspect=inspect
cam=dict(yaw=.8,pitch=.5,distance=1.4,target=[0,.1,0])
def diag():return json.loads(js('JSON.stringify(window.lab.diagnostics())'))
def show(time=1):
 command('open_model',dict(path=str(model),sequence=2,time=time))
 command('render_preview',dict(time=time,ground=False,camera=cam))
 return pixels()
def lit(im):
 bg=im.getpixel((0,0));return [(x,y) for y in range(im.height) for x in range(im.width) if max(abs(a-b) for a,b in zip(im.getpixel((x,y)),bg))>5]
def bound(im):
 # Static bones have their bind pose; project file positions independently.
 yaw,pitch=cam['yaw'],cam['pitch'];offset=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
 eye=[cam['target'][i]+cam['distance']*offset[i] for i in range(3)]
 right=[-math.sin(yaw),math.cos(yaw),0];up=[-math.cos(yaw)*math.sin(pitch),-math.sin(yaw)*math.sin(pitch),math.cos(pitch)]
 dot=lambda a,b:sum(x*y for x,y in zip(a,b));f=im.height/(2*math.tan(math.pi/8));projected=[]
 for p in points:
  rel=[p[i]-eye[i] for i in range(3)];depth=-dot(rel,offset)
  projected.append([im.width/2+f*dot(rel,right)/depth,im.height/2-f*dot(rel,up)/depth])
 return [min(p[0] for p in projected)-2,min(p[1] for p in projected)-2,max(p[0] for p in projected)+2,max(p[1] for p in projected)+2]
try:
 wait('!!window.lab');frame=show();d=diag();layout=d['geometry']
 assert layout['stride']==40 and layout['color']==24 and layout['uvOffsets'][:2]==[28,32] and layout['tangent']==36,layout
 assert not state()['missingTextures'] and d['webglError']==0
 pixels_lit=lit(frame);box=bound(frame)
 assert len(pixels_lit)>300,len(pixels_lit)
 outside=sum(not(box[0]<=x<=box[2] and box[1]<=y<=box[3]) for x,y in pixels_lit)
 assert outside==0,(outside,box)
 frame.save(ROOT/'output/amon-fixed.png')
 command('set_time',dict(time=1));assert max(v[1] for v in ImageChops.difference(frame,pixels()).getextrema())<=1
 command('set_time',dict(time=1.4));assert ImageChops.difference(frame,pixels()).getbbox() is not None
 # Switch between absent/present COLOR0 in the same WebGL context.
 command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.2));assert diag()['webglError']==0
 again=show();assert len(lit(again))>300 and diag()['webglError']==0
 colors={}
 for variant in ['red','blue','transparent']:
  im=show();pts=lit(im);colors[variant]=len(pts)
  if variant=='transparent':assert len(pts)==0,len(pts)
  else:
   assert len(pts)>300
   strongest=max((im.getpixel(p) for p in pts),key=lambda p:max(p));channel=0 if variant=='red' else 2
   assert strongest[channel]>100 and strongest[2-channel]<5,(variant,strongest)
 result=dict(passed=True,packaged=packaged,vertexCount=213,layout=layout,litPixels=len(pixels_lit),pixelsOutsideProjectedMesh=outside,projectedBounds=box,colorFixtures=colors,repeatSeek=True,animation=True,reload=True)
 (ROOT/('output/vertex-layout-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k!='layout'}))
finally:
 view.close();service.stop()

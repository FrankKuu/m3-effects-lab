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
app=QApplication([]);service=Service(ROOT/'output/purple-ring-test-session');service.start()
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


original_inspect=service.inspect
variant='animated'
def inspect(path):
 r=original_inspect(path)
 # Isolate ring UV motion from the distortion particles and ground.
 for m in r['displacementMaterials']:
  m['strengthFactor']['initValue']=0;m['strengthFactor']['header']['animId']=0xffffffff
 if variant=='static':
  for m in r['materials']:
   for key,layers in m.items():
    if key.endswith('Layer') and isinstance(layers,list):
     for layer in layers:
      layer['uvOffset']['header']['animId']=0xffffffff
 return r
service.inspect=inspect
model=ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile_cursor_effect/aiur_voidtendril_voidzone_missile_cursor_effect.m3'
cam=dict(yaw=.8,pitch=.75,distance=6,target=[0,0,0])
def diagnostic():return json.loads(js('JSON.stringify(window.lab.diagnostics())'))
def layer(d,name):return next(x for x in d['animation']['layers'] if x['layer']==name)
def changed(a,b):return sum(max(p)>3 for p in ImageChops.difference(a,b).get_flattened_data())
try:
 wait('!!window.lab')
 command('open_model',dict(path=str(model),sequence=1,time=1.))
 command('render_preview',dict(time=1.,ground=True,camera=cam))
 first=pixels();d1=diagnostic()
 for name in ['diffuseLayer','alphaMaskLayer','emissiveLayer']:
  assert layer(d1,name)['track']=='GLstand_Loop',(name,d1)
 assert abs(layer(d1,'diffuseLayer')['uvOffset'][0]-.1)<1e-6
 assert abs(layer(d1,'emissiveLayer')['uvOffset'][1]+.1)<1e-6
 assert abs(d1['emitters'][0]['alphaControls'][1]-3/255)<1e-9
 # 25 local loops later: local pose matches, while the global UV keeps moving.
 command('set_time',dict(time=7.65));later=pixels();d2=diagnostic()
 assert abs(d2['animation']['localFrame']-d1['animation']['localFrame'])<1e-6
 assert abs(layer(d2,'diffuseLayer')['uvOffset'][0]-.765)<1e-6
 animated_pixels=changed(first,later);assert animated_pixels>1000,animated_pixels
 first.save(ROOT/'output/purple-ring-stand-1s.png');later.save(ROOT/'output/purple-ring-stand-7s.png')
 pump(.25);assert pixels().tobytes()==later.tobytes(),'Paused frame moved'
 command('set_time',dict(time=1.));assert changed(first,pixels())==0,'Seek was not deterministic'
 # A global loop wraps independently of the 266 ms local sequence.
 command('set_time',dict(time=10.25));d3=diagnostic()
 assert abs(layer(d3,'diffuseLayer')['uvOffset'][0]-.025)<1e-6
 variant='static'
 command('open_model',dict(path=str(model),sequence=1,time=1.))
 command('render_preview',dict(time=1.,ground=True,camera=cam));a=pixels()
 command('set_time',dict(time=7.65));b=pixels()
 static_pixels=changed(a,b);assert static_pixels<10,static_pixels
 assert diagnostic()['webglError']==0
 result=dict(passed=True,packaged=packaged,animatedPixels=animated_pixels,staticControlPixels=static_pixels,globalTimes=[d1['animation'],d2['animation'],d3['animation']],packedAlpha=d1['emitters'][0]['alphaControls'],pauseStable=True,seekDeterministic=True)
 (ROOT/('output/purple-ring-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k!='globalTimes'}))
finally:
 view.close();service.stop()

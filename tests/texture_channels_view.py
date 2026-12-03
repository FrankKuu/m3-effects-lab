"""Verify DDS RGB/alpha remain independent through the real material upload path."""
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
app=QApplication([]);service=Service(ROOT/'output/texture-channel-test-session');service.start()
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

fixture=ROOT/'output/texture-channel-test-session/probe.png'
original_inspect=service.inspect
variant='rgb'
def inspect(path):
 r=original_inspect(path)
 if variant=='fire':return r
 m=r['materials'][0]
 for key,values in m.items():
  if key.endswith('Layer') and isinstance(values,list):
   for layer in values:layer['flags']=0;layer['path']=''
 m.update(flags=24,additionalFlags=0,blendMode=0,unknown2481ae8a=2,emisMult=3,emisBlendType=2)
 layer=m['emissiveLayer' if variant=='emissive' else 'diffuseLayer'][0]
 layer.update(flags=0,path='probe.png',colorChannelSetting=1 if variant=='rgba' else 0,fresnelType=0,uvSource=0)
 for key,value in [('brightness',1),('brightMult',1),('midtoneOffset',0)]:
  layer[key]['initValue']=value;layer[key]['header']['animId']=0xffffffff
 r['textureUrls']={'probe.png':service.register(fixture)}
 return r
service.inspect=inspect
try:
 wait('!!window.lab');records=[]
 for variant,rgba,expected in [
  ('rgb',(240,80,20,32),(240,80,20)),
  ('rgba',(240,80,20,32),tuple(round(x*32/255) for x in (240,80,20))),
  ('transparent_rgb',(240,80,20,0),(240,80,20)),
  ('emissive',(60,20,5,32),(180,60,15)),
 ]:
  Image.new('RGBA',(2,2),rgba).save(fixture)
  command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.4))
  im=pixels();actual=im.getpixel((im.width//2,im.height//2))
  error=max(abs(a-b) for a,b in zip(actual,expected));assert error<=2,(variant,actual,expected)
  assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
  records.append(dict(case=variant,input=rgba,actual=actual,expected=expected))
 variant='fire'
 command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/neutral/genericfire_medium_coop/genericfire_medium_coop.m3'),sequence=2,time=1.5))
 command('render_preview',dict(time=1.5,ground=True,camera=dict(yaw=.8,pitch=.55,distance=5,target=[0,0,.8])))
 im=pixels();im.save(ROOT/'output/fire-fixed.png')
 reds=sum(1 for r,g,b in im.get_flattened_data() if r>150 and r>g*2 and r>b*2)
 assert reds>1000,reds
 assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
 result=dict(passed=True,packaged=packaged,cases=records,fireBrightRedPixels=reds,officialParityVerified=False)
 (ROOT/('output/texture-channels-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

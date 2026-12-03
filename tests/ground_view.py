"""Verify the optional ground in real Qt WebGL and packaged resources."""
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
app=QApplication([]);service=Service(ROOT/'output/ground-test-session');service.start()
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

try:
 wait('!!window.lab')
 command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/protoss/alarak_attack_beam/alarak_attack_beam.m3'),sequence=2,time=.4))
 command('set_camera',dict(yaw=0,pitch=.55,distance=5,target=[0,-1.6,0]))
 assert not state()['ground'];before=state();off=pixels()
 toggle();assert state()['ground'];assert before['time']==state()['time'];on=pixels()
 diff=ImageChops.difference(on,off);changed=sum(1 for p in diff.get_flattened_data() if max(p)>3)
 assert changed>off.width*off.height*.2,changed
 on.save(ROOT/'output/ground-preview.png');view.grab().save(str(ROOT/'output/ground-interface.png'))
 toggle();roundtrip=pixels();error=max(v[1] for v in ImageChops.difference(off,roundtrip).getextrema());assert error<=1,error
 # Screenshot/MCP option and checkbox reflect the same state.
 command('render_preview',dict(time=.4,ground=True));assert js("document.getElementById('ground').checked")
 command('set_camera',dict(yaw=.8,pitch=.3));rotated=pixels();assert rotated.tobytes()!=on.tobytes()
 assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
 js("document.getElementById('play').click()");pump(.3);playing=state();assert playing['playing']
 toggle();pump(.25);assert state()['playing'] and state()['time']>playing['time']
 command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.4));command('render_preview',dict(time=.4,ground=True))
 assert state()['ground'];assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
 result=dict(passed=True,packaged=packaged,changedPixels=changed,roundtripMaxError=error,playbackPreserved=True)
 (ROOT/('output/ground-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

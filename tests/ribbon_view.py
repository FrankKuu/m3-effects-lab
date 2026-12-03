"""Actual Qt WebGL ribbon regression: reproducible geometry and textured beam pixels."""
import base64,io,json,math,os,subprocess,sys,time
from PIL import Image,ImageChops
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-logging --no-first-run --enable-webgl'
from PySide6.QtCore import QUrl,Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from app.service import Service
app=QApplication([]);service=Service(ROOT);service.start()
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
def compare_pixels(a,b):
 a=Image.open(io.BytesIO(base64.b64decode(a.split(',')[1]))).convert('RGB')
 b=Image.open(io.BytesIO(base64.b64decode(b.split(',')[1]))).convert('RGB')
 assert a.size==b.size
 delta=ImageChops.difference(a,b);error=max(x[1] for x in delta.getextrema())
 # One-byte framebuffer rounding is possible across identical alpha-blended draws.
 assert error<=1,(error,delta.getbbox())
 return error

try:
 wait('!!window.lab')
 name=sys.argv[1] if len(sys.argv)>1 else 'alarak_coop_airattack_missile'
 model=ROOT/'reference-library/Assets/effects/protoss'/name/(name+'.m3')
 output=sys.argv[2] if len(sys.argv)>2 else 'ribbon'
 state=command('open_model',dict(path=str(model),sequence=2,time=1))
 command('set_camera',dict(yaw=.8,pitch=.5,distance=12,target=[0,-4,0]))
 command('set_time',dict(time=1,seed=12345))
 frame=js("document.getElementById('canvas').toDataURL('image/png')")
 (ROOT/('output/'+output+'.png')).write_bytes(base64.b64decode(frame.split(',')[1]))
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert not state['missingTextures'] and d['webglError']==0
 assert len(d['ribbons'])==(4 if name=='alarak_attack_beam_strong' else 2) and all(r['segments']==31 for r in d['ribbons'])
 assert all(max(r['size'])>0 for r in d['ribbons'])
 repeat=command('render_preview',dict(time=1,seed=12345))
 repeatError=compare_pixels(repeat['png'],frame)
 assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['ribbons']==d['ribbons']
 from ribbon_pixels import assert_beam_pixels
 probes=assert_beam_pixels(Image.open(io.BytesIO(base64.b64decode(frame.split(',')[1]))),repeat['camera'],d['ribbons'])
 command('set_camera',dict(yaw=1.5,pitch=.3))
 rotated=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert rotated['ribbons']==d['ribbons'],'Paused camera changed beam world centers'
 again=command('set_camera',repeat['camera'])
 cameraError=compare_pixels(js("document.getElementById('canvas').toDataURL('image/png')"),frame)
 report=dict(passed=True,officialParityVerified=False,state=repeat,diagnostics=d,midSpanPixels=probes,maxRepeatPixelError=repeatError,maxCameraPixelError=cameraError)
 report['state'].pop('png',None)
 (ROOT/('output/'+output+'-validation.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps({k:report[k] for k in ('passed','midSpanPixels','maxRepeatPixelError','maxCameraPixelError')}))
finally:
 view.close();service.stop()

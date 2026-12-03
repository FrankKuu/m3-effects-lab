"""Actual Qt WebGL regression: paused BBSC updates and textured UV shader samples."""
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
try:
 wait('!!window.lab')
 model=ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile/aiur_voidtendril_voidzone_missile.m3'
 results=[]
 for seq in [0,1,2]:
  state=command('open_model',dict(path=str(model),sequence=seq,time=.4))
  state=command('set_camera',dict(yaw=.8,pitch=.5,distance=4,target=[0,0,0]))
  frame=command('render_preview',dict(time=.4,seed=12345))
  (ROOT/f'output/voidball-sequence-{seq}.png').write_bytes(base64.b64decode(frame['png'].split(',')[1]))
  d=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
  assert not state['missingTextures'] and d['webglError']==0
  assert [e['meshTriangles'] for e in d['emitters']]==[0,960,960,960]
  modes=[p['mode'] for p in d['drawOrder']]
  assert modes[0]==0 and all(m!=0 for m in modes[1:]),modes
  for e in d['emitters'][1:]:
   if e['bounds']:assert max(abs(v) for values in e['bounds'].values() for v in values)<2,e
  if seq!=2:
   assert all(e['live']>0 for e in d['emitters'][1:])
   im=Image.open(io.BytesIO(base64.b64decode(frame['png'].split(',')[1]))).convert('RGB')
   w,h=im.size;crop=im.crop((w//2-100,h//2-100,w//2+100,h//2+100))
   assert sum(max(c)>60 for c in crop.getdata())>1000
   repeated=command('render_preview',dict(time=.4,seed=12345))
   rd=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
   assert rd['emitters']==d['emitters'],'Mesh emission changed on identical seek'
  results.append(dict(sequence=seq,state=state,diagnostics=d))
 (ROOT/'output/voidball-validation.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 print(json.dumps([dict(sequence=r['sequence'],emitters=r['diagnostics']['emitters'],order=r['diagnostics']['drawOrder']) for r in results]))
finally:
 view.close();service.stop()

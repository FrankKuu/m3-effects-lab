"""Verify the official particle Flipbook UV transform exclusion in Qt WebGL."""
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
app=QApplication([]);service=Service(ROOT/'output/particle-uv-test-session');service.start()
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

original_inspect=service.inspect
variant='original'
def inspect(path):
 r=original_inspect(path)
 if variant=='full':return r
 for i,p in enumerate(r['particles']):
  if i!=3:p['flags']|=0x400000
 layer=r['materials'][2]['emissiveLayer'][0]
 if variant in ('changed','explicit'):
  for key,value in [('uvOffset',dict(x=.2,y=-.3)),('uvAngle',dict(x=.1,y=-.2,z=.7)),('uvTiling',dict(x=1.6,y=2.3))]:
   layer[key]['initValue']=value;layer[key]['header']['animId']=0xffffffff
 if variant=='identity':
  layer['uvTiling']['initValue']=dict(x=1,y=1);layer['uvTiling']['header']['animId']=0xffffffff
 if variant=='explicit':layer['uvSource']=0
 if variant=='atlas':
  r['particles'][3].update(numberOfColumns=2,numberOfRows=2,columnWidth=.5,rowHeight=.5)
 return r
service.inspect=inspect
try:
 wait('!!window.lab');images={};records=[]
 for variant in ['original','identity','changed','explicit','atlas','full']:
  command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile_impact/aiur_voidtendril_voidzone_missile_impact.m3'),sequence=0,time=.36))
  command('render_preview',dict(time=.36,ground=variant=='full',camera=dict(yaw=.8,pitch=1.05,distance=15,target=[0,0,.1])))
  d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));assert d['webglError']==0,d
  images[variant]=pixels()
 for case in ['identity','changed','explicit','atlas']:
  diff=ImageChops.difference(images['original'],images[case])
  error=max(v[1] for v in diff.getextrema())
  changed=sum(1 for p in diff.get_flattened_data() if max(p)>2)
  if case in ('identity','changed'):assert error<=1,(case,error)
  else:assert changed>1000,(case,changed)
  records.append(dict(case=case,maxPixelDifference=error,changedPixels=changed))
 images['full'].save(ROOT/'output/impact-flipbook-fixed.png')
 result=dict(passed=True,packaged=packaged,cases=records,officialParityVerified=False)
 (ROOT/('output/particle-uv-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

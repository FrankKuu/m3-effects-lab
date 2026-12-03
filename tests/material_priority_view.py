"""Verify transparent priority using the impact model and real Qt WebGL."""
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
app=QApplication([]);service=Service(ROOT/'output/material-priority-test-session');service.start()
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

import copy
original_inspect=service.inspect
variant='authored'
def inspect(path):
 r=copy.deepcopy(original_inspect(path))
 if variant=='neutral':
  for m in r['materials']:m['priority']=0
 elif variant=='shifted':
  for m in r['materials']:m['priority']-=200
 elif variant=='composite':
  original_ref=len(r['materialReferences'])
  r['materialReferences'].append(copy.deepcopy(r['materialReferences'][0]))
  ghost=copy.deepcopy(r['materials'][2]);ghost.update(priority=-10,nameText='zero-alpha-priority-probe')
  ghost_ref=len(r['materialReferences'])
  r['materialReferences'].append(dict(materialType=1,materialIndex=len(r['materials'])))
  r['materials'].append(ghost)
  composite=len(r['composites'])
  r['composites'].append(dict(sections=[dict(materialReferenceIndex=original_ref,alphaFactor=1),dict(materialReferenceIndex=ghost_ref,alphaFactor=0)]))
  r['materialReferences'][0]=dict(materialType=3,materialIndex=composite)
 return r
service.inspect=inspect
try:
 wait('!!window.lab');images={};records=[]
 for variant in ['neutral','authored','shifted','composite']:
  command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile_impact/aiur_voidtendril_voidzone_missile_impact.m3'),sequence=0,time=.36))
  command('render_preview',dict(time=.36,ground=True,camera=dict(yaw=.8,pitch=1.05,distance=15,target=[0,0,.1])))
  d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));assert d['webglError']==0,d
  assert len(d['emitters'])==11 and all(e['live']>0 for e in d['emitters'])
  order=d['effectDrawOrder'];priorities=[p['priority'] for p in order]
  assert priorities==sorted(priorities),order
  if variant=='authored':assert [p['index'] for p in order]==[5,6,7,9,10,8,3,4,0,2],order
  if variant=='composite':assert [p['priority'] for p in order if p['index']==0]==[-10,54],order
  im=pixels();images[variant]=im
  bright=sum(1 for r,g,b in im.get_flattened_data() if b>150 and r>100 and b>g*1.4)
  records.append(dict(case=variant,brightPurplePixels=bright,order=order))
 before,after=records[0]['brightPurplePixels'],records[1]['brightPurplePixels']
 assert after>1000 and after>max(1,before)*5,(before,after)
 for case in ['shifted','composite']:
  error=max(v[1] for v in ImageChops.difference(images['authored'],images[case]).getextrema())
  assert error<=1,(case,error)
 images['authored'].save(ROOT/'output/impact-priority-fixed.png')
 result=dict(passed=True,packaged=packaged,cases=records,officialParityVerified=False)
 (ROOT/('output/material-priority-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=True,packaged=packaged,brightBefore=before,brightAfter=after,compositeAndNegativePriorityPassed=True)))
finally:
 view.close();service.stop()

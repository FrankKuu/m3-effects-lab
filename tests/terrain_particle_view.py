"""Verify terrain-oriented particles and colored mesh geometry in actual Qt WebGL."""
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
app=QApplication([]);service=Service(ROOT/'output/terrain-particle-test-session');service.start()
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
variant='normal'
def inspect(path):
 r=original_inspect(path)
 if variant!='normal':
  for i,ref in enumerate(r['materialReferences']):
   if i!=r['particles'][0]['materialReferenceIndex']:ref['materialType']=0
  for p in r['particles']:
   for key in ['emissionAreaRadius','emissionSpeed1']:
    p[key]['initValue']=0;p[key]['header']['animId']=0xffffffff
   if variant=='billboard':p['particleType']=0
 return r
service.inspect=inspect
model=ROOT/'reference-library/Assets/effects/protoss/alarak_coop_empower_powerup/alarak_coop_empower_powerup.m3'
cam=dict(yaw=.8,pitch=.9,distance=7,target=[0,0,.3])
def diag():return json.loads(js('JSON.stringify(window.lab.diagnostics())'))
def lit(im):
 bg=im.getpixel((0,0));return sum(max(abs(a-b) for a,b in zip(p,bg))>5 for p in im.get_flattened_data())
def show(mode):
 global variant
 variant=mode
 command('open_model',dict(path=str(model),sequence=1,time=.3))
 command('render_preview',dict(time=.3,ground=False,camera=cam))
 return pixels()
try:
 wait('!!window.lab');im=show('normal');d=diag()
 assert d['geometry']['stride']==36 and d['geometry']['color']==24
 assert d['meshBatches']>=4 and d['emitters'][0]['live']>0 and d['webglError']==0
 assert lit(im)>1000
 im.save(ROOT/'output/empower-fixed.png');axes=d['emitters'][0]['renderAxes']
 assert all(abs(a[2])<1e-9 for a in axes),axes
 command('set_camera',dict(yaw=-1.2,pitch=.25));assert diag()['emitters'][0]['renderAxes']==axes,'Terrain quad followed camera'
 command('set_model_position',dict(height=2));assert diag()['emitters'][0]['renderAxes']==axes
 command('set_model_position',dict(height=0))
 im=show('terrain');assert diag()['meshBatches']==0
 visible=lit(im);assert visible>1000,visible
 origin=diag()['emitters'][0]['origin']
 command('set_camera',dict(yaw=.8,pitch=0,distance=7,target=origin));edge=lit(pixels())
 assert edge==0,edge # All isolated particles lie in the camera's horizontal plane.
 show('billboard');command('set_camera',dict(yaw=.8,pitch=0,distance=7,target=origin));control=lit(pixels())
 assert control>1000,control # Previous fallback remains visible edge-on.
 im=show('normal');command('set_time',dict(time=.3));err=max(x[1] for x in ImageChops.difference(im,pixels()).getextrema());assert err<=1,err
 command('set_time',dict(time=.55));assert ImageChops.difference(im,pixels()).getbbox() is not None
 assert diag()['webglError']==0
 result=dict(passed=True,packaged=packaged,meshStride=36,terrainAxes=axes,visibleTerrainPixels=visible,edgeOnTerrainPixels=edge,edgeOnBillboardControlPixels=control,cameraIndependent=True,heightIndependent=True,animated=True,repeatSeekError=err)
 (ROOT/('output/terrain-particle-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
finally:
 view.close();service.stop()

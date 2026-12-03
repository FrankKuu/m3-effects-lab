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
app=QApplication([]);service=Service(ROOT/'output/displacement-test-session');service.start()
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

variant='normal'
original_inspect=service.inspect
def inspect(path):
 r=original_inspect(path)
 if variant.startswith('fixture'):
  def const(ref,value):
   ref['header']['animId']=0xffffffff;ref['initValue']=value
  for m in r['displacementMaterials']:
   const(m['strengthFactor'],0 if variant=='fixture_zero' else 2)
   normal=m['normalLayer'][0];normal['flags']=0x400
   const(normal['color'],dict(red=0 if variant=='fixture_y' else 255,green=255 if variant=='fixture_y' else 0,blue=0,alpha=255))
   mask=m['strengthLayer'][0];mask['flags']=0x400;mask['colorChannelSetting']=2
   const(mask['color'],dict(red=255,green=255,blue=255,alpha=255))
  for p in r['particles']:
   p['particleType']=0
   const(p['rotationValues1'],dict(x=0,y=0,z=0));const(p['particleSizes1'],dict(x=4,y=4,z=4))
   for key in ['initialColor1','middleColor1','finalColor1']:const(p[key],dict(red=255,green=255,blue=255,alpha=255))
 for m in r['displacementMaterials']:
  if variant=='strength_zero':m['strengthFactor']['initValue']=0;m['strengthFactor']['header']['animId']=0xffffffff
  if variant=='mask_zero':
   layer=m['strengthLayer'][0];layer['flags']=0x400;layer['colorChannelSetting']=2
   layer['color']['initValue']={'red':255,'green':255,'blue':255,'alpha':0};layer['color']['header']['animId']=0xffffffff
 if variant=='alpha_zero':
  for p in r['particles']:
   for key in ['initialColor1','middleColor1','finalColor1']:
    p[key]['initValue']['alpha']=0;p[key]['header']['animId']=0xffffffff
 return r
service.inspect=inspect
model=ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile_cursor_effect/aiur_voidtendril_voidzone_missile_cursor_effect.m3'
cam=dict(yaw=.8,pitch=.75,distance=6,target=[0,0,0])
def render_variant(v):
 global variant
 variant=v
 command('open_model',dict(path=str(model),sequence=1,time=1.))
 command('render_preview',dict(time=1.,ground=True,camera=cam))
 return pixels()
def diff_count(a,b):return sum(1 for p in ImageChops.difference(a,b).get_flattened_data() if max(p)>3)
try:
 wait('!!window.lab')
 on=render_variant('normal');on.save(ROOT/'output/displacement-preview.png')
 diagnostic=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert diagnostic['displacement']['drawCalls']>0,diagnostic
 assert diagnostic['webglError']==0,diagnostic
 command('set_time',dict(time=1.));repeat=pixels()
 error=max(x[1] for x in ImageChops.difference(on,repeat).getextrema());assert error<=1,error
 command('set_time',dict(time=1.3));animated=pixels();assert diff_count(on,animated)>100
 baseline=render_variant('strength_zero');baseline.save(ROOT/'output/displacement-before.png')
 count=diff_count(on,baseline);assert count>500,count
 zero_alpha=render_variant('alpha_zero');zero_mask=render_variant('mask_zero')
 for label,im in [('vertexAlpha',zero_alpha),('strengthMask',zero_mask)]:
  error=max(x[1] for x in ImageChops.difference(baseline,im).getextrema());assert error<=1,(label,error)
 render_variant('normal');view.resize(1100,780);pump(.3)
 command('set_camera',dict(yaw=-.6,pitch=.45));assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
 command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.4))
 assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
 render_variant('normal');assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['displacement']['drawCalls']>0
 # Constant normal fixtures isolate screen-axis conversion and exact UV offset on real GPU.
 pixel_cases=[]
 for distance in (6,9):
  cam['distance']=distance
  base=render_variant('fixture_zero');center=state()['particleBounds']['center']
  yaw,pitch=cam['yaw'],cam['pitch'];eye=[cam['target'][k]+distance*v for k,v in enumerate([math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)])]
  forward=[(cam['target'][k]-eye[k])/distance for k in range(3)]
  right=[-math.sin(yaw),math.cos(yaw),0];up=[-math.cos(yaw)*math.sin(pitch),-math.sin(yaw)*math.sin(pitch),math.cos(pitch)]
  delta=[center[k]-eye[k] for k in range(3)];dot=lambda a,b:sum(x*y for x,y in zip(a,b))
  depth=dot(delta,forward);f=1/math.tan(math.pi/8);px=(dot(delta,right)*f/(base.width/base.height)/depth+1)*base.width/2-.5;py=(1-dot(delta,up)*f/depth)*base.height/2-.5
  def sample(x,y):
   ix,iy=math.floor(x),math.floor(y);a,b=x-ix,y-iy
   return [sum(base.getpixel((ix+dx,iy+dy))[k]*(a if dx else 1-a)*(b if dy else 1-b) for dx in (0,1) for dy in (0,1)) for k in range(3)]
  for axis in ('x','y'):
   actual=render_variant('fixture_'+axis);offset=2*.1*f/depth*base.height/2
   errors=[];signals=[]
   for dx in range(-90,91,5):
    for dy in range(-90,91,5):
     x,y=round(px+dx),round(py+dy);expected=sample(x+(offset if axis=='x' else 0),y+(offset if axis=='y' else 0))
     signal=max(abs(a-b) for a,b in zip(base.getpixel((x,y)),expected))
     if signal<8:continue
     errors.append(max(abs(a-b) for a,b in zip(actual.getpixel((x,y)),expected)));signals.append(signal)
   assert len(errors)>=10,(axis,distance,'fixture did not exercise textured pixels',len(errors))
   assert max(errors)<=3,(axis,distance,offset,max(errors))
   pixel_cases.append(dict(axis=axis,distance=distance,pixelOffset=offset,pixels=len(errors),maxError=max(errors),maxSignal=max(signals)))
 result=dict(passed=True,pixelCases=pixel_cases,packaged=packaged,changedPixels=count,repeatSeek=True,zeroStrength=True,zeroMask=True,zeroVertexAlpha=True,animated=True,resizeAndReload=True,diagnostic=diagnostic['displacement'])
 (ROOT/('output/displacement-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
finally:
 view.close();service.stop()

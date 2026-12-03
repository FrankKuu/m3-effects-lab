"""Verify the optional ground in real Qt WebGL and packaged resources."""
import base64,io,json,math,os,subprocess,sys,time
from PIL import Image,ImageChops
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-logging --no-first-run --enable-webgl'
from PySide6.QtCore import QUrl,Qt,QPoint,QPointF,QEvent
from PySide6.QtGui import QMouseEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from app.service import Service
import app.service as service_module
packaged='--packaged' in sys.argv
if packaged:service_module.ROOT=ROOT/'dist/M3EffectsLab/_internal'
app=QApplication([]);service=Service(ROOT/'output/model-motion-test-session');service.start()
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

def click(id):
 rect=json.loads(js("JSON.stringify((()=>{const r=document.getElementById("+json.dumps(id)+").getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})())"))
 QTest.mouseClick(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(round(rect[0]),round(rect[1])));pump(.06)
def mouse(x,y):
 rect=json.loads(js("JSON.stringify((()=>{const r=document.getElementById('canvas').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})())"))
 send_move(QPoint(round(rect[0]+rect[2]*x),round(rect[1]+rect[3]*y)));pump(.045)
def send_move(point,buttons=Qt.MouseButton.NoButton):
 # QTest.mouseMove routes via the OS cursor, which does not enter a hidden window.
 widget=view.focusProxy();event=QMouseEvent(QEvent.Type.MouseMove,QPointF(point),QPointF(widget.mapToGlobal(point)),Qt.MouseButton.NoButton,buttons,Qt.KeyboardModifier.NoModifier)
 app.sendEvent(widget,event)
def height(z):js("document.getElementById('model-height').value="+json.dumps(str(z))+";document.getElementById('model-height').dispatchEvent(new Event('input',{bubbles:true}));");pump(.04)
def diagnostic():return json.loads(js('JSON.stringify(window.lab.diagnostics())'))
try:
 wait('!!window.lab');assert state()['modelPosition']==[0,0,0] and not state()['followMouse']
 command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.3));still=pixels();height(1.5)
 assert state()['modelPosition']==[0,0,1.5] and diagnostic()['instancePosition']==[0,0,1.5]
 assert pixels().tobytes()!=still.tobytes()
 height(-.25);assert state()['modelPosition'][2]==-.25;height(1.5)
 command('open_model',dict(path=str(ROOT/'examples/NanaKey_EF_PlasmaBallV3_Trails.m3'),time=.3));assert state()['modelPosition']==[0,0,1.5]
 command('render_preview',dict(time=.3,ground=True,camera=dict(yaw=.8,pitch=.85,distance=12,target=[0,0,1.5])))
 before=diagnostic();view.setMouseTracking(True);view.focusProxy().setMouseTracking(True);js("window.pointerEvents=[];document.getElementById('canvas').addEventListener('pointermove',e=>window.pointerEvents.push([e.clientX,e.clientY,e.buttons]));");click('follow-mouse');assert state()['followMouse'];mouse(.35,.6)
 moved=state()['modelPosition'];assert abs(moved[0])+abs(moved[1])>.5 and moved[2]==1.5,(moved,js('JSON.stringify(window.pointerEvents)'),state())
 after=diagnostic();assert after['ribbons'][0]['centerline']==before['ribbons'][0]['centerline'],'Moving emitter translated existing trail'
 delta=[after['emitters'][0]['origin'][k]-before['emitters'][0]['origin'][k] for k in range(3)]
 assert max(abs(delta[k]-(moved[k]-[0,0,1.5][k])) for k in range(3))<.001,(delta,moved)
 click('play')
 for x,y in [(.35,.6),(.4,.55),(.45,.5),(.5,.52),(.55,.58),(.6,.63),(.65,.6)]:mouse(x,y)
 click('play');assert not state()['playing']
 d=diagnostic();assert d['webglError']==0 and not state()['playbackError'];line=d['ribbons'][0]['centerline']
 assert len(line)>10 and max(math.dist(line[0],v) for v in line)>1,(len(line),line)
 before=state();image=pixels();command('render_preview',dict(preserveSimulation=True));assert state()==before
 assert diagnostic()['ribbons'][0]['centerline']==line
 snap=pixels();diff=ImageChops.difference(snap,image);changed=sum(1 for p in diff.get_flattened_data() if max(p)>1)
 assert changed<=50,(changed,diff.getextrema()) # A few antialiased ribbon edge pixels may vary on redraw.
 image.save(ROOT/'output/model-motion-trail.png')
 click('follow-mouse');pos=state()['modelPosition'];assert pos==[0,0,1.5] and not state()['followMouse']
 assert diagnostic()['instancePosition']==pos and diagnostic()['ribbons'][0]['centerline']==line
 mouse(.25,.7);assert state()['modelPosition']==pos
 click('follow-mouse')
 # Camera dragging remains separate from cursor-follow movement.
 rect=json.loads(js("JSON.stringify((()=>{const r=document.getElementById('canvas').getBoundingClientRect();return [r.x+r.width*.5,r.y+r.height*.6]})())"))
 a=QPoint(round(rect[0]),round(rect[1]));b=QPoint(a.x()+45,a.y()+20)
 before=state();QTest.mousePress(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,a);send_move(b,Qt.MouseButton.LeftButton);QTest.mouseRelease(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,b);pump(.1)
 assert state()['camera']!=before['camera'] and state()['modelPosition']==before['modelPosition']
 click('follow-mouse');assert state()['modelPosition']==[0,0,1.5]
 assert js("document.getElementById('reset-xy')===null")
 click('follow-mouse')
 view.resize(1100,780);pump(.2)
 assert js("['model-height','follow-mouse','sequence-picker','ground'].every(id=>{const r=document.getElementById(id).getBoundingClientRect();return r.width>0&&r.x>=0&&r.right<=innerWidth})")
 view.grab().save(str(ROOT/'output/model-motion-interface.png'))
 # A seek remains deterministic at the current model position; model change restores XY.
 command('set_model_position',dict(x=2,y=-1,height=.75));command('set_time',dict(time=.4));a=pixels();command('set_time',dict(time=.4));assert a.tobytes()==pixels().tobytes()
 command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.3));assert state()['modelPosition']==[0,0,.75]
 # A library missile emits world-space particles: moving its origin must not drag live particles.
 missile=ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile/aiur_voidtendril_voidzone_missile.m3'
 command('open_model',dict(path=str(missile),sequence=1,time=.25))
 command('render_preview',dict(time=.25,ground=True,camera=dict(yaw=.8,pitch=.85,distance=8,target=[0,0,.75])))
 before=diagnostic();mouse(.35,.6);after=diagnostic()
 assert [e['bounds'] for e in before['emitters']]==[e['bounds'] for e in after['emitters']]
 assert before['emitters'][0]['origin']!=after['emitters'][0]['origin']
 click('play')
 for x,y in [(.35,.6),(.4,.55),(.45,.5),(.5,.52),(.55,.58),(.6,.63),(.65,.6)]:mouse(x,y)
 click('play');pixels().save(ROOT/'output/model-motion-missile.png')
 click('tab-controls');before=state();click('capture');wait("document.getElementById('status').textContent.startsWith('截图已保存：')")
 assert state()==before and list(service.output.glob('preview-*.png'))
 assert diagnostic()['webglError']==0
 result=dict(passed=True,packaged=packaged,heightMovesMesh=True,mouseMovesEmitter=True,existingTrailPreserved=True,trailPoints=len(line),capturePreservesTrajectory=True,worldParticlesPreserved=True,screenshotButtonPreservesTrajectory=True,cameraDragPreserved=True,seekDeterministic=True)
 (ROOT/('output/model-motion-'+('packaged' if packaged else 'source')+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
finally:
 view.close();service.stop()

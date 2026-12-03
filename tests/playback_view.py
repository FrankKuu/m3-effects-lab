"""Exercise real play/pause controls across slow asynchronous texture loading."""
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
app=QApplication([]);service=Service(ROOT/'output/playback-test-session');service.start()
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

def snapshot():
 return json.loads(js("JSON.stringify({playing:window.lab.state().playing,error:window.lab.state().playbackError,seconds:window.lab.state().time,button:document.getElementById('play').textContent,disabled:document.getElementById('play').disabled,time:document.getElementById('time').textContent,errors:window.playbackErrors})"))

def click_play():
 rect=json.loads(js("JSON.stringify((()=>{const r=document.getElementById('play').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})())"))
 QTest.mouseClick(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(round(rect[0]),round(rect[1])))
 pump(.06)

def pixels():return js("document.getElementById('canvas').toDataURL('image/png')")

try:
 wait('!!window.lab')
 js("window.playbackErrors=[];window.addEventListener('error',e=>window.playbackErrors.push(e.message));window.originalBitmap=window.createImageBitmap;window.createImageBitmap=async(...args)=>{await new Promise(resolve=>setTimeout(resolve,250));return window.originalBitmap(...args);}")
 records=[]
 models=[('effects/neutral/aiur_voidtendril_voidzone_missile/aiur_voidtendril_voidzone_missile.m3',1),('ui/feedback/aibeaconassault/aibeaconassault.m3',0),('effects/protoss/alarak_attack_beam/alarak_attack_beam.m3',2)]
 for model,sequence in models:
  command('open_model',dict(path=str(ROOT/'reference-library/Assets'/model),sequence=sequence,time=.4))
  before=snapshot();still=pixels();assert not before['disabled'],before
  click_play();pump(.65);after=snapshot()
  assert after['playing'] and after['button']=='Ⅱ',after
  assert after['seconds']>before['seconds']+.1,(before,after)
  assert not after['errors'] and not after['error'],after
  animated=pixels();assert animated!=still,'Animation time advanced but framebuffer did not change'
  click_play();paused=snapshot();pump(.25);assert snapshot()==paused,'Pause did not freeze the animation'
  assert not paused['playing'] and paused['button']=='▶',paused
  click_play();pump(.3);resumed=snapshot();assert resumed['seconds']>paused['seconds']+.05
  # Keep playing while loading the next model to exercise the async transition.
  records.append(dict(model=model,before=before,playing=after,paused=paused,resumed=resumed))
 # Animation selection stays visible while browsing the library, and preserves playback.
 assert js("document.getElementById('tab-library').getAttribute('aria-selected')==='true'")
 assert js("document.getElementById('sequence-picker').getClientRects().length===1&&!document.getElementById('sequence').disabled")
 # Moving popup focus must never fill multiple selected rows or commit early.
 js("document.getElementById('sequence-picker').focus();document.getElementById('sequence-picker').click()")
 assert js("document.querySelectorAll('#sequence-options [aria-selected=true]').length===1")
 before_sequence=js('window.lab.state().sequence')
 QTest.keyClick(view.focusProxy(),Qt.Key.Key_Home);pump(.05)
 assert js('window.lab.state().sequence')==before_sequence
 assert js("document.querySelectorAll('#sequence-options [aria-selected=true]').length===1")
 QTest.keyClick(view.focusProxy(),Qt.Key.Key_Return);pump(.15)
 assert js('window.lab.state().sequence===0&&window.lab.state().playing')
 js("document.getElementById('sequence-picker').click()")
 QTest.keyClick(view.focusProxy(),Qt.Key.Key_End);QTest.keyClick(view.focusProxy(),Qt.Key.Key_Escape)
 assert js('window.lab.state().sequence===0&&document.getElementById("sequence-options").hidden')
 js("document.getElementById('sequence-picker').click()")
 rect=json.loads(js("JSON.stringify((()=>{const r=document.getElementById('sequence-option-2').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})())"))
 QTest.mouseClick(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(round(rect[0]),round(rect[1])))
 pump(.15);assert js('window.lab.state().sequence===2&&window.lab.state().playing&&document.getElementById("sequence-options").hidden')
 js("document.getElementById('sequence-picker').click()")
 pump(.2)
 assert js('!document.getElementById("sequence-options").hidden')
 assert js("[...document.querySelectorAll('#sequence-options [role=option]')].filter(o=>getComputedStyle(o).backgroundColor==='rgb(215, 181, 119)').length===1")
 view.grab().save(str(ROOT/'output/animation-dropdown-fixed.png'))
 QTest.keyClick(view.focusProxy(),Qt.Key.Key_Escape)
 js("{const select=document.getElementById('sequence');select.value=1;select.dispatchEvent(new Event('change',{bubbles:true}));}")
 pump(.25);assert js('window.lab.state().sequence===1&&window.lab.state().playing&&window.lab.state().time>0')
 click_play()
 js("{const select=document.getElementById('sequence');select.value=2;select.dispatchEvent(new Event('change',{bubbles:true}));}")
 pump(.15);assert js('window.lab.state().sequence===2&&!window.lab.state().playing&&window.lab.state().time===0')
 # Default EXE size: the animation selector and ground checkbox remain inside the viewport.
 view.resize(1100,780);pump(.15)
 assert js("['sequence-picker','ground','editor-capture'].every(id=>{const r=document.getElementById(id).getBoundingClientRect();return r.width>0&&r.x>=0&&r.right<=innerWidth})")
 view.grab().save(str(ROOT/'output/library-animation-interface.png'))
 click_play()
 # Scrubbing intentionally pauses, and pressing play resumes from the chosen time.
 js("const timeline=document.getElementById('timeline');timeline.value=.25;timeline.dispatchEvent(new Event('input',{bubbles:true}));")
 wait('!window.lab.state().playing');assert abs(snapshot()['seconds']-.25)<.01
 click_play();pump(.25);assert snapshot()['seconds']>.3
 # Timeline loop remains playable after resetting the simulation.
 js("document.getElementById('duration').value=.3;document.getElementById('duration').dispatchEvent(new Event('change'))")
 pump(.8);looped=snapshot();assert looped['playing'] and 0<=looped['seconds']<=.31,looped
 js("document.getElementById('duration').value=5;document.getElementById('duration').dispatchEvent(new Event('change'))")
 # A transient render failure must pause visibly, without destroying RAF forever.
 js("window.testGL=document.getElementById('canvas').getContext('webgl');window.oldClear=window.testGL.clear;window.testGL.clear=()=>{window.testGL.clear=window.oldClear;throw Error('playback recovery test');}")
 wait('!!window.lab.state().playbackError');failed=snapshot();assert not failed['playing']
 click_play();pump(.3);recovered=snapshot();assert recovered['playing'] and recovered['error'] is None,recovered
 # Library auto-play uses the same recovered clock.
 js("document.getElementById('library-search').value='aibeaconassault';document.getElementById('library-search').dispatchEvent(new Event('input'));document.getElementById('library-autoplay').checked=true;document.querySelector('#library-results button').click();")
 wait("window.lab.state().model.toLowerCase().endsWith('aibeaconassault.m3')&&!window.lab.state().busy&&window.lab.state().playing")
 t=snapshot()['seconds'];pump(.3);assert snapshot()['seconds']>t+.05
 report=dict(passed=True,packaged=packaged,slowBitmapMs=250,records=records,looped=looped,recovery=dict(failed=failed,recovered=recovered),libraryAutoplay=True)
 output=ROOT/('output/playback-'+('packaged' if packaged else 'source')+'-validation.json')
 output.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps(dict(passed=True,packaged=packaged,models=len(records),report=str(output))))
finally:
 view.close();service.stop()

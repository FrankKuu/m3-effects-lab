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
 data=json.loads(subprocess.check_output(['node',str(ROOT/'tests/region-uv.test.cjs'),'--gpu'],text=True,encoding='utf-8'))
 result=json.loads(js('JSON.stringify(('+ (ROOT/'tests/region_uv_gpu.js').read_text()+')('+json.dumps(data)+'))'))
 assert 'error' not in result and result['maxError']<=1,result
 model=ROOT/'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile_cursor_effect/aiur_voidtendril_voidzone_missile_cursor_effect.m3'
 state=command('open_model',dict(path=str(model),sequence=1,time=.5))
 command('set_camera',dict(yaw=.8,pitch=.6,distance=5,target=[0,0,0]))
 frame=js("document.getElementById('canvas').toDataURL('image/png')")
 (ROOT/'output/purple-ring-corrected.png').write_bytes(base64.b64decode(frame.split(',')[1]))
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert not state['missingTextures'] and d['webglError']==0
 assert d['regions']==[dict(regionUV=True,uvwMult=.5083333253860474,uvwOffset=.5083333253860474)],d['regions']
 # Region uniforms must reset when switching from compressed v5 UVs to the older beacon.
 state=command('open_model',dict(path=str(ROOT/'reference-library/Assets/ui/feedback/aibeacondetect/aibeacondetect.m3'),sequence=1,time=1))
 old=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert old['webglError']==0 and old['regions'] and all(not r['regionUV'] for r in old['regions'])
 report=dict(passed=True,officialParityVerified=False,uvGPU=result,ring=d,legacy=old,screenshot=str(ROOT/'output/purple-ring-corrected.png'))
 (ROOT/'output/region-uv-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=True,uvGPU=result,modelSwitch=True)))
finally:
 view.close();service.stop()

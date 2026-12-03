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
 model=ROOT/'reference-library/Assets/ui/feedback/aibeacondetect/aibeacondetect.m3'
 state=command('open_model',dict(path=str(model),sequence=1,time=1))
 assert not state['missingTextures']
 frames=[];matrices=[]
 for yaw in [.8,2.2,.8]:
  state=command('set_camera',dict(yaw=yaw,pitch=.35,distance=8,target=[0,0,1.7]))
  # No seek: camera-only command must update paused skeleton, at unchanged time.
  assert abs(state['time']-1)<1e-8
  d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));assert d['webglError']==0
  bone=d['billboardBones'][0];assert bone['index']==1 and bone['type']==6
  matrices.append(bone['worldMatrix'])
  frames.append(js("document.getElementById('canvas').toDataURL('image/png')"))
 a,b,c=matrices
 assert max(abs(x-y) for x,y in zip(a,b))>.5
 assert max(abs(x-y) for x,y in zip(a,c))<1e-6
 assert max(abs(a[k]-b[k]) for k in [12,13,14])<1e-6
 for k in [0,4,8]:assert abs(math.dist(a[k:k+3],[0,0,0])-math.dist(b[k:k+3],[0,0,0]))<1e-5
 for i,frame in enumerate(frames):(ROOT/f'output/beacon-camera-{i}.png').write_bytes(base64.b64decode(frame.split(',')[1]))
 images=[Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGB') for f in frames]
 # Antialiased edge coverage may round by one byte after a camera roundtrip.
 replayError=max(hi for lo,hi in ImageChops.difference(images[0],images[2]).getextrema())
 assert replayError<=1,replayError
 assert ImageChops.difference(images[0],images[1]).getbbox() is not None
 (ROOT/'output/beacon-bbsc-uv-size.png').write_bytes(base64.b64decode(frames[0].split(',')[1]))
 node="const {fragment}=require('./web/material-shader.cjs');const {uvMatrix}=require('./web/model-transforms.cjs');const f=require('./reverse/evidence/beacon-transform-oracle.json');console.log(JSON.stringify({fragment,cases:f.uv.map(v=>({...v,rows:uvMatrix(v.offset,v.angle,v.tile)}))}));"
 data=json.loads(subprocess.check_output(['node','-e',node],cwd=ROOT,text=True,encoding='utf-8'))
 source=(ROOT/'tests/uv_gpu.js').read_text()
 result=json.loads(js('JSON.stringify(('+source+')('+json.dumps(data)+'))'))
 assert 'error' not in result,result
 assert result['maxError']<=2,result
 report=dict(passed=True,officialParityVerified=False,pausedCameraReplay=True,replayPixelError=replayError,billboardMatrices=matrices,uvGPU=result,screenshot=str(ROOT/'output/beacon-bbsc-uv-size.png'))
 (ROOT/'output/beacon-view-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=True,pausedCameraReplay=True,uvGPU=result)))
finally:
 view.close();service.stop()

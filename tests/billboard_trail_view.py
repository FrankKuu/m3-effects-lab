"""Replay a moving library missile with a controlled RAF clock in real WebGL."""
from pathlib import Path
exec((Path(__file__).parent/'ground_view.py').read_text(encoding='utf-8').split('\ntry:\n')[0])
from PySide6.QtWebEngineCore import QWebEngineScript
script=QWebEngineScript();script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentCreation)
script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
script.setSourceCode('''window.testNow=0;window.testFrames=[];
performance.now=()=>testNow;
window.requestAnimationFrame=fn=>(testFrames.push(fn),testFrames.length);
window.testTick=ms=>{testNow+=ms;const frames=testFrames;testFrames=[];frames.forEach(fn=>fn(testNow));};''')
page.scripts().insert(script);view.reload()
baseline='--baseline' in sys.argv
try:
 wait("!!window.lab&&typeof testTick==='function'")
 path=ROOT/'reference-library/Assets/effects/protoss/amonshard_blue_aoe_missile/amonshard_blue_aoe_missile.m3'
 command('open_model',dict(path=str(path),sequence=2,time=.3))
 command('set_model_position',dict(x=0,y=4,height=.5))
 command('render_preview',dict(time=.3,ground=True,camera=dict(yaw=.8,pitch=.65,distance=5,target=[0,1,.5])))
 js("document.getElementById('play').click()")
 for i in range(1,61):
  js("window.lab.command('set_model_position',{y:"+str(4-i/15)+"});testTick(1000/120)")
 js("document.getElementById('play').click()")
 # Capture actual uploaded effect vertices, not a reimplementation of geometry.
 js('''window.trailUploads=[];const g=document.getElementById('canvas').getContext('webgl');
 window.originalBufferData=g.bufferData.bind(g);
 g.bufferData=(target,data,usage)=>{if(target===g.ARRAY_BUFFER&&data instanceof Float32Array&&data.length%11===0)trailUploads.push(Array.from(data));return originalBufferData(target,data,usage);};''')
 command('render_preview',dict(preserveSimulation=True))
 uploads=json.loads(js('JSON.stringify(trailUploads)'))
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));s=state()
 assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError']
 assert [r['type'] for r in d['ribbons']]==[2,0]
 assert len(uploads)==len(d['effectDrawOrder'])==2
 suffix='before' if baseline else ('packaged' if packaged else 'source')
 pixels().save(ROOT/('output/amonshard-trail-'+suffix+'.png'))
 row=d['effectDrawOrder'].index(next(p for p in d['effectDrawOrder'] if p['index']==1))
 v=[uploads[row][i:i+3] for i in range(0,len(uploads[row]),11)]
 radius=math.dist(v[-4],v[-1])/2
 if not baseline:
  r=d['ribbons'][1];expected=r['size'][0]*.25*r['emitterScale']
  assert abs(radius-expected)<1e-5,(radius,expected)
  assert math.dist([(a+b)/2 for a,b in zip(v[-4],v[-1])],r['origin'])<1e-5
  # Correct camera-facing width is perpendicular to the path; camera orbit leaves the path fixed.
  tangent=[r['centerline'][-1][k]-r['centerline'][-2][k] for k in range(3)]
  side=[v[-4][k]-v[-1][k] for k in range(3)]
  assert abs(sum(a*b for a,b in zip(tangent,side)))<1e-6
  command('set_camera',dict(yaw=1.3,pitch=.4))
  after=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
  assert after['ribbons']==d['ribbons']
  assert s['ribbonRevision']=='official-planar-trails-20261002'
 result=dict(passed=not baseline,baseline=baseline,packaged=packaged,halfWidth=radius,ribbons=d['ribbons'],officialParityVerified=False)
 (ROOT/('output/amonshard-trail-'+suffix+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=not baseline,baseline=baseline,packaged=packaged,halfWidth=radius,segments=[r['segments'] for r in d['ribbons']])))
finally:
 view.close();service.stop()

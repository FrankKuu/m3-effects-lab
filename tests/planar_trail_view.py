"""Check actual type-1 ribbon vertex width and camera-independent orientation."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
baseline='--baseline' in sys.argv
try:
 wait("!!window.lab&&typeof testTick==='function'")
 model=ROOT/'reference-library/Assets/effects/protoss/arbiter_purifier_coop_missile/arbiter_purifier_coop_missile.m3'
 command('open_model',dict(path=str(model),sequence=1,time=.5))
 command('set_model_position',dict(height=.15))
 command('render_preview',dict(time=.5,ground=True,camera=dict(yaw=.8,pitch=.4,distance=1.6,target=[0,.06,.15])))
 js('''window.uploads=[];const gl=document.getElementById('canvas').getContext('webgl'),upload=gl.bufferData.bind(gl);
 gl.bufferData=(target,data,usage)=>{if(data instanceof Float32Array&&data.length>0&&data.length%11===0)uploads.push(Array.from(data));return upload(target,data,usage);};''')
 command('render_preview',dict(preserveSimulation=True))
 def ribbon_data():
  d=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
  arrays=json.loads(js('JSON.stringify(uploads)'))
  row=d['effectDrawOrder'].index(next(p for p in d['effectDrawOrder'] if p['kind']=='ribbon'))
  return d,arrays[row]
 d,data=ribbon_data();r=d['ribbons'][0];assert d['webglError']==0 and not state()['missingTextures']
 suffix='before' if baseline else ('packaged' if packaged else 'source')
 pixels().save(ROOT/('output/arbiter-planar-'+suffix+'.png'))
 radius=math.dist(data[-44:-41],data[-11:-8])/2
 if not baseline:
  expected=r['size'][0]*r['emitterScale']*.25
  assert abs(radius-expected)<1e-6,(radius,expected)
  assert abs(r['velocity'][0])<1e-6 and r['velocity'][1]>0 and abs(r['velocity'][2])<1e-6,r
  assert math.dist([(a+b)/2 for a,b in zip(data[-44:-41],data[-11:-8])],r['origin'])<1e-6
  js('uploads=[]');command('set_camera',dict(yaw=1.6,pitch=.7))
  after,rotated=ribbon_data();assert data==rotated,'Planar ribbon must not turn with camera'
  # Replay translation to ensure world-space birth widths remain correct.
  js("document.getElementById('play').click()")
  for i in range(1,31):
   command('set_model_position',dict(x=i*.005));js('testTick(1000/120)')
  js("document.getElementById('play').click();uploads=[]")
  command('render_preview',dict(preserveSimulation=True));moving,vertices=ribbon_data()
  assert moving['webglError']==0 and moving['ribbons'][0]['segments']>2
  assert abs(math.dist(vertices[-44:-41],vertices[-11:-8])/2-expected)<1e-6
 result=dict(passed=not baseline,baseline=baseline,packaged=packaged,halfWidth=radius,ribbon=r)
 (ROOT/('output/arbiter-planar-'+suffix+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=not baseline,halfWidth=radius,scale=r['emitterScale'],velocity=r['velocity'])))
finally:
 view.close();service.stop()

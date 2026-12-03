"""Razorplague legacy particle motion and terrain direction regression."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
baseline='--baseline' in sys.argv
try:
 wait("!!window.lab&&typeof testTick==='function'")
 path=ROOT/'reference-library/Assets/effects/zerg/razorplague/razorplague.m3'
 command('open_model',dict(path=str(path),sequence=0,time=2))
 command('render_preview',dict(time=2,ground=True,camera=dict(yaw=.8,pitch=1.2,distance=25,target=[0,0,.5])))
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));s=state()
 assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError']
 suffix='before' if baseline else ('packaged' if packaged else 'source')
 original=pixels();original.save(ROOT/('output/razorplague-'+suffix+'.png'))
 if not baseline:
  e=d['emitters']
  assert [p['additionalFlags'] for p in e]==[3,11,11,11,11,8,11,11]
  assert [p['simulationSpace'] for p in e]==['local']+['world']*7
  for i,low,high in [(0,3,5),(1,1,2.2),(2,2,2.5),(3,2,2.5),(4,.5,.8)]:
   a,b=e[i]['lifetimeRange'];assert low<=a<b<=high+1e-6 and b-a>(high-low)*.6,(i,a,b)
  assert e[1]['live']>170 and e[4]['live']>45
  a,b=e[4]['renderAxes'];v=e[4]['sample']['velocity']
  assert abs(a[2])+abs(b[2])<1e-9
  assert abs(b[0]*v[1]-b[1]*v[0])<1e-7 and sum(x*y for x,y in zip(b,v))>0
  assert abs(math.hypot(*b)/math.hypot(*a)-max(.375,.375*math.hypot(*v)))<1e-6
  command('set_camera',dict(yaw=1.4,pitch=.5))
  orbit=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
  assert orbit['emitters'][4]['renderAxes']==e[4]['renderAxes']
  command('set_model_position',dict(x=3,y=-2,height=1))
  command('render_preview',dict(preserveSimulation=True))
  moved=json.loads(js('JSON.stringify(window.lab.diagnostics())'))['emitters']
  for i in range(1,6):assert moved[i]['sample']['position']==e[i]['sample']['position'],i
  assert math.dist([e[0]['sample']['position'][k]+[3,-2,1][k] for k in range(3)],moved[0]['sample']['position'])<1e-5
  command('set_model_position',dict(x=0,y=0,height=0))
  command('render_preview',dict(time=2,camera=dict(yaw=.8,pitch=1.2)))
  assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['emitters']==e
  # WebGL texture/filter rounding can differ by two 8-bit levels on orbit return.
  assert max(v[1] for v in ImageChops.difference(original,pixels()).getextrema())<=2
  js("document.getElementById('play').click()")
  for i in range(30):js('testTick(1000/60)')
  js("document.getElementById('play').click()")
  assert state()['time']>2.4 and not state()['playbackError']
  for sequence in (1,2):
   command('render_preview',dict(sequence=sequence,time=.35))
   assert not state()['playbackError'] and json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
 (ROOT/('output/razorplague-'+suffix+'-validation.json')).write_text(json.dumps(dict(passed=not baseline,packaged=packaged,officialParityVerified=False,diagnostics=d),indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=not baseline,packaged=packaged,live=[e['live'] for e in d['emitters']],legacyFlags=[e.get('additionalFlags') for e in d['emitters']])))
finally:
 view.close();service.stop()

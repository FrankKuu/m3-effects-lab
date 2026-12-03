"""Real WebGL regression: zero-speed particles driven by a local radial force."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split("baseline=")[0])
baseline='--baseline' in sys.argv
try:
 wait("!!window.lab&&typeof testTick==='function'")
 path=ROOT/'reference-library/Assets/effects/terran/psioniclashchargeup/psioniclashchargeup.m3'
 command('open_model',dict(path=str(path),sequence=0,time=.5))
 command('render_preview',dict(time=.5,ground=False,camera=dict(yaw=.8,pitch=.45,distance=6,target=[0,0,0])))
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));s=state()
 assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError']
 e=d['emitters'][0]
 suffix='before' if baseline else ('packaged' if packaged else 'source')
 shot=pixels();shot.save(ROOT/('output/psionic-force-'+suffix+'.png'))
 blue=sum(1 for r,g,b in shot.get_flattened_data() if b>g+12 and b>r+25 and b>65)
 assert e['live']>20,e
 if baseline: assert all(abs(v)<1e-8 for axis in e['renderAxes'] for v in axis),e
 else:
  assert blue>100,blue
  assert max(abs(v) for axis in e['renderAxes'] for v in axis)>1e-3,e
  assert e['motion']['moving']>20 and e['motion']['inward']>20,e
  assert e['forceCount']==1,e
  command('set_model_position',dict(x=3,y=-2,height=1))
  command('render_preview',dict(preserveSimulation=True))
  translated=json.loads(js('JSON.stringify(window.lab.diagnostics())'))['emitters'][0]
  assert math.dist(translated['forceCenters'][0],e['forceCenters'][0])<1e-5,translated
  assert translated['motion']==e['motion'],translated
  # Continue playback; inward motion must persist after moving the whole model.
  js("document.getElementById('play').click()")
  for i in range(20):js('testTick(1000/60)')
  js("document.getElementById('play').click()")
  playing=json.loads(js('JSON.stringify(window.lab.diagnostics())'))['emitters'][0]
  assert playing['motion']['moving']>30 and playing['motion']['inward']>30,playing
 (ROOT/('output/psionic-force-'+suffix+'-validation.json')).write_text(json.dumps(dict(passed=not baseline,baseline=baseline,packaged=packaged,bluePixels=blue,emitter=e),indent=2),encoding='utf-8')
 print(json.dumps(dict(baseline=baseline,packaged=packaged,bluePixels=blue,emitter=e)))
finally:
 view.close();service.stop()

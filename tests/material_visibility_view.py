"""Real WebGL regression: hidden material suppresses live particles and mesh."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
try:
 wait("!!window.lab&&typeof testTick==='function'")
 source=service.inspect
 mode='visible'
 def inspect(path):
  r=source(path)
  for m in r['materials']:
   m['_version']=16 if mode=='legacy' else max(17,m['_version'])
   m['flags']=(m['flags']|0x80000000) if mode=='visible' else (m['flags']&0x7fffffff)
  return r
 service.inspect=inspect
 results=[]
 for model,time_value in [('creations/Assets/effects/sakura_fall/sakura_fall.m3',5),('examples/WhiteBox.m3',.5)]:
  snapshots={};diagnostics={}
  for mode in ['visible','hidden','legacy']:
   command('open_model',dict(path=str(ROOT/model),sequence=1 if 'sakura' in model else 0,time=time_value))
   command('render_preview',dict(time=time_value,ground=False,camera=dict(yaw=.8,pitch=.32,distance=13 if 'sakura' in model else 5,target=[0,0,2.7 if 'sakura' in model else 0])))
   d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));diagnostics[mode]=d;snapshots[mode]=pixels()
   assert d['webglError']==0 and not state()['playbackError']
   if 'sakura' in model:
    assert d['emitters'][0]['live']>=80
    assert bool(d['effectDrawOrder'])==(mode!='hidden')
   else:assert bool(d['meshBatches'])==(mode!='hidden')
  changed=sum(max(p)>8 for p in ImageChops.difference(snapshots['visible'],snapshots['hidden']).get_flattened_data())
  assert changed>300,(model,changed)
  assert snapshots['visible'].tobytes()==snapshots['legacy'].tobytes()
  results.append(dict(model=model,changedPixels=changed,legacyUnchanged=True))
 service.inspect=source
 result=dict(passed=True,packaged=packaged,cases=results)
 (ROOT/('output/material-visibility-'+('packaged' if packaged else 'source')+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

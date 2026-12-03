"""Render the library source and blue creation at matching times/camera."""
from pathlib import Path
exec((Path(__file__).parent/'ground_view.py').read_text(encoding='utf-8').split('\ntry:\n')[0])
try:
 wait('!!window.lab')
 dest=ROOT/'creations/Assets/effects/blue_malash_storm'
 camera=dict(yaw=.8,pitch=1.0,distance=15,target=[0,0,.3])
 captures=[]
 for name,path in [('red',ROOT/'reference-library/Assets/effects/protoss/alarak_malash_storm/alarak_malash_storm.m3'),('blue',dest/'blue_malash_storm.m3')]:
  command('open_model',dict(path=str(path),sequence=1,time=2.))
  command('render_preview',dict(sequence=1,time=2.,seed=12345,ground=True,camera=camera))
  s=state();d=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
  assert not s['missingTextures'] and not s['playbackError'] and d['webglError']==0
  im=pixels();im.save(ROOT/f'output/blue-storm-{name}.png');captures.append(im)
  if name=='blue':
   im.save(dest/'preview.png')
   # Original STC collections and animation selection must remain usable.
   for sequence in range(6):
    command('render_preview',dict(sequence=sequence,time=.6,ground=True,camera=camera))
    assert not state()['playbackError']
    assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['webglError']==0
 def chroma(im):
  ps=list(im.get_flattened_data())
  return dict(red=sum(r>g*1.25+8 and r>b*1.25+8 for r,g,b in ps),blue=sum(b>r*1.25+8 and b>g*1.1+5 for r,g,b in ps))
 counts=[chroma(im) for im in captures]
 assert counts[1]['blue']>100 and counts[1]['red']<counts[0]['red']*.1,counts
 result=dict(passed=True,source=counts[0],creation=counts[1],sequencesRendered=6,officialParityVerified=False)
 (dest/'lab-validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

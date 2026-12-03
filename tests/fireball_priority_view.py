"""Mesh and particle priority integration in the ravager fireball."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
import copy
baseline='--baseline' in sys.argv
original_inspect=service.inspect
variant='authored'
def inspect(path):
 r=copy.deepcopy(original_inspect(path))
 if variant=='mesh-only':
  for p in r['particles']:p['emissionRate']=0;p['partEmit']=0
  for p in r['ribbons']:p['active']=0
 elif variant=='fire-last':
  r['materials'][1]['priority']=100
 elif variant=='shifted':
  for m in r['materials']:m['priority']-=200
 return r
service.inspect=inspect
try:
 wait("!!window.lab&&typeof testTick==='function'")
 path=ROOT/'reference-library/Assets/effects/zerg/ravager_artillery_missile_upgrade/ravager_artillery_missile_upgrade.m3'
 images={};records=[]
 for variant in ['authored','mesh-only','fire-last','shifted']:
  command('open_model',dict(path=str(path),sequence=0,time=.6))
  command('render_preview',dict(time=.6,ground=False,camera=dict(yaw=.8,pitch=.5,distance=2.4,target=[0,0,.05])))
  d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));s=state()
  assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError']
  shot=pixels();images[variant]=shot
  white=sum(1 for r,g,b in shot.get_flattened_data() if r>220 and g>210 and b>160)
  records.append(dict(variant=variant,whitePixels=white,drawOrder=d.get('transparentDrawOrder'),emitters=d['emitters']))
 suffix='before' if baseline else ('packaged' if packaged else 'source')
 images['authored'].save(ROOT/('output/fireball-'+suffix+'.png'))
 images['mesh-only'].save(ROOT/('output/fireball-mesh-only-'+suffix+'.png'))
 if not baseline:
  order=records[0]['drawOrder'];assert order and [p['priority'] for p in order]==sorted(p['priority'] for p in order),order
  assert [p['kind'] for p in order][:4]==['particle','particle','mesh','mesh'],order
  assert records[0]['whitePixels']>records[2]['whitePixels']*1.5,records
  assert max(v[1] for v in ImageChops.difference(images['authored'],images['shifted']).getextrema())<=1
 (ROOT/('output/fireball-'+suffix+'-validation.json')).write_text(json.dumps(dict(passed=not baseline,packaged=packaged,cases=records),indent=2),encoding='utf-8')
 print(json.dumps(dict(baseline=baseline,packaged=packaged,whitePixels={r['variant']:r['whitePixels'] for r in records},drawOrder=records[0]['drawOrder'])))
finally:
 view.close();service.stop()

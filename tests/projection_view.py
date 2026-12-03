"""Real WebGL planar PROJ receiver regression; no edits to reference M3 files."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
import copy
original_inspect=service.inspect
variant='authored'
attenuation_override=None
def inspect(path):
 r=copy.deepcopy(original_inspect(path))
 if variant=='absent':r['projections']=[]
 if variant=='inactive':
  for p in r['projections']:p['active']=0
 if attenuation_override is not None:
  for p in r['projections']:p['attenuationPlaneDistance']=attenuation_override
 return r
service.inspect=inspect
def diagnostics():return json.loads(js('JSON.stringify(window.lab.diagnostics())'))
def changed(a,b):return sum(max(p)>4 for p in ImageChops.difference(a,b).get_flattened_data())
try:
 wait("!!window.lab&&typeof testTick==='function'")
 path=ROOT/'reference-library/Assets/effects/protoss/sentry_purifier_energy_forcefield/sentry_purifier_energy_forcefield.m3'
 images={};records={}
 js('''window.projectionUniforms=[];const gl=document.getElementById('canvas').getContext('webgl'),draw=gl.drawArrays.bind(gl);gl.drawArrays=(...args)=>{const p=gl.getParameter(gl.CURRENT_PROGRAM);if(gl.getUniformLocation(p,'u_projectionMin')){const row={};for(const n of ['u_alpha','u_modAlpha','l4.multAddAlpha','l4.uvRow0','l4.uvRow1','l6.multAddAlpha','l6.uvRow0','l6.uvRow1'])row[n]=gl.getUniform(p,gl.getUniformLocation(p,n));projectionUniforms.push(row);}return draw(...args);};''')
 suffix='packaged' if packaged else 'source'
 for variant in ['absent','authored','inactive']:
  command('open_model',dict(path=str(path),sequence=1,time=2))
  command('set_model_position',dict(x=0,y=0,height=0))
  command('render_preview',dict(time=2,ground=True,camera=dict(yaw=.8,pitch=.9,distance=16,target=[0,0,.5])))
  d=diagnostics();s=state()
  assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError'],d
  images[variant]=pixels();records[variant]=d['projections']
  images[variant].save(ROOT/('output/projection-'+variant+'-'+suffix+'.png'))
 assert records['authored'][0]['drawCalls']==1,records
 assert records['inactive'][0]['drawCalls']==0
 assert changed(images['absent'],images['inactive'])==0
 ring_pixels=changed(images['authored'],images['absent']);assert ring_pixels>1000,ring_pixels
 variant='authored'
 command('open_model',dict(path=str(path),sequence=1,time=2))
 command('render_preview',dict(time=2,ground=False,camera=dict(yaw=.8,pitch=.9,distance=16,target=[0,0,.5])))
 assert diagnostics()['projections'][0]['drawCalls']==0
 command('render_preview',dict(time=2,ground=True))
 before=diagnostics()['projections'][0]
 command('set_model_position',dict(x=3,y=-2,height=0))
 moved=diagnostics()['projections'][0]
 assert moved['drawCalls']==1
 assert math.dist(moved['matrix'][12:15],[before['matrix'][12]+3,before['matrix'][13]-2,before['matrix'][14]])<1e-5
 assert changed(images['authored'],pixels())>1000
 command('set_model_position',dict(x=0,y=0,height=20))
 elevated=diagnostics()['projections'][0]
 assert not elevated['intersectsGround'] and elevated['drawCalls']==0,elevated
 command('set_model_position',dict(x=0,y=0,height=0))
 command('render_preview',dict(time=2))
 pixels().save(ROOT/('output/projection-return-'+suffix+'.png'))
 assert changed(images['authored'],pixels())==0
 assert diagnostics()['projections'][0]['matrix']==before['matrix']
 # Compare projection-on/off at identical heights. This measures the actual
 # rendered light, cancelling the dome, particles and floor from both images.
 attenuation_cases=[]
 for height,attenuation_override in [(0,None),(.8,None),(1.1,None),(1.5,None),(0,.5)]:
  pair={}
  for variant in ('absent','authored'):
   command('open_model',dict(path=str(path),sequence=1,time=2))
   command('set_model_position',dict(x=0,y=0,height=height))
   command('render_preview',dict(time=2,ground=True,camera=dict(yaw=.8,pitch=.9,distance=16,target=[0,0,.5])))
   pair[variant]=pixels()
  blue=sum(max(0,a[2]-b[2]) for a,b in zip(pair['authored'].get_flattened_data(),pair['absent'].get_flattened_data()))
  attenuation_cases.append(dict(height=height,distance=attenuation_override,blueDifference=blue))
 strength=[r['blueDifference'] for r in attenuation_cases]
 assert strength[0]>100000 and strength[1]>strength[0]*.75,strength
 assert strength[0]*.2<strength[2]<strength[0]*.7,strength
 assert strength[3]==0,strength
 assert strength[0]*.25<strength[4]<strength[0]*.75,strength
 attenuation_override=None
 command('open_model',dict(path=str(path),sequence=1,time=2))
 command('set_model_position',dict(x=0,y=0,height=0))
 # This sample has constant projection UVs in GLstand. Record the actual
 # uploaded uniforms across time; do not mistake a static layer for a UV test.
 uniform_samples=[]
 for t in (0,.5,2,4):
  command('render_preview',dict(sequence=2,time=t,ground=True))
  uniform_samples.append(json.loads(js('JSON.stringify(projectionUniforms.slice(-1)[0])')))
 for sequence in (0,2,3):
  command('render_preview',dict(sequence=sequence,time=.5))
  assert diagnostics()['webglError']==0 and not state()['playbackError']
 result=dict(passed=True,packaged=packaged,ringChangedPixels=ring_pixels,records=records,elevated=elevated,attenuationCases=attenuation_cases,uniformSamples=uniform_samples,officialParityVerified=False)
 (ROOT/('output/projection-'+suffix+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=True,packaged=packaged,ringChangedPixels=ring_pixels)))
finally:
 view.close();service.stop()

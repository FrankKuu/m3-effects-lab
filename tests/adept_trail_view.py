"""Stand 01 movement; compare real ribbon radiance against the previous LDR path."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('\nbaseline=')[0])
try:
 wait("!!window.lab&&typeof testTick==='function'")
 command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/protoss/adept_missile/adept_missile.m3'),sequence=1,time=.3))
 command('set_model_position',dict(x=0,y=4,height=.5))
 command('render_preview',dict(time=.3,ground=True,camera=dict(yaw=.8,pitch=.65,distance=3,target=[0,1,.5])))
 js("document.getElementById('play').click()")
 for i in range(1,61):js("window.lab.command('set_model_position',{y:"+str(4-i/15)+"});testTick(1000/120)")
 js("document.getElementById('play').click()")
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));s=state()
 assert s['sequence']==1 and s['materialRevision']=='official-geometry-visibility-20261002'
 assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError']
 assert d['ribbons'][0]['segments']>25 and d['effectDrawOrder'][0]['alpha']==1
 js('''window.trailTestMode='fixed';const gl=document.getElementById('canvas').getContext('webgl');
 const draw=gl.drawArrays.bind(gl);window.trailUniforms=null;
 gl.drawArrays=(...args)=>{
  const p=gl.getParameter(gl.CURRENT_PROGRAM),l=gl.getUniformLocation(p,'u_weightSourceAlpha');
  if(l){
   trailUniforms={alpha:gl.getUniform(p,gl.getUniformLocation(p,'u_alpha')),emissive:gl.getUniform(p,gl.getUniformLocation(p,'u_emisMult'))};
   if(trailTestMode==='hidden')return;
   if(trailTestMode==='legacy'){gl.uniform1i(l,0);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);}
  }
  return draw(...args);
 };''')
 frames={}
 for mode in ['fixed','legacy','hidden']:
  js('trailTestMode='+json.dumps(mode));command('render_preview',dict(preserveSimulation=True));frames[mode]=pixels()
  assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['ribbons']==d['ribbons']
 assert json.loads(js('JSON.stringify(trailUniforms)'))==dict(alpha=1,emissive=3)
 # Measure ribbon-only contribution over exactly the same ground and mesh frame.
 def energy(frame):
  return sum(max(0,b-c) for (_,_,b),(_,_,c) in zip(frame.get_flattened_data(),frames['hidden'].get_flattened_data()))
 before,after=energy(frames['legacy']),energy(frames['fixed'])
 assert before>0 and after>before*1.6,(before,after)
 suffix='packaged' if packaged else 'source'
 for mode in ['fixed','legacy']:frames[mode].save(ROOT/('output/adept-stand01-'+suffix+'-'+mode+'.png'))
 result=dict(passed=True,packaged=packaged,blueContributionBefore=before,blueContributionAfter=after,unchangedGeometry=True,emissiveMultiplier=3,sequence='Stand 01',officialParityVerified=False)
 (ROOT/('output/adept-stand01-'+suffix+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
finally:
 view.close();service.stop()

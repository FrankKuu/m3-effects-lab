"""Real moving M3: compare normal trail UVs with the former reversed UVs."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('\nbaseline=')[0])
try:
 wait("!!window.lab&&typeof testTick==='function'")
 command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/protoss/mothershipcoremissile/mothershipcoremissile.m3'),sequence=0,time=.3))
 command('set_model_position',dict(x=0,y=2,height=.5))
 command('render_preview',dict(time=.3,ground=True,camera=dict(yaw=0,pitch=.65,distance=3,target=[0,.6,.5])))
 js("document.getElementById('play').click()")
 for i in range(1,61):js("window.lab.command('set_model_position',{y:"+str(2-i/30)+"});testTick(1000/120)")
 js("document.getElementById('play').click()")
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));s=state()
 assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError']
 assert d['ribbons'][0]['segments']>=28 and len(d['emitters'])==3
 ribbon=next(i for i,p in enumerate(d['effectDrawOrder']) if p['kind']=='ribbon')
 js('''window.trailMode='fixed';window.effectUploadIndex=0;window.trailVertices=null;
 const gl=document.getElementById('canvas').getContext('webgl'),upload=gl.bufferData.bind(gl),draw=gl.drawArrays.bind(gl);
 gl.bufferData=(target,data,usage)=>{
  if(target===gl.ARRAY_BUFFER&&data instanceof Float32Array&&data.length%11===0){
   window.currentEffectIndex=effectUploadIndex++;
   if(currentEffectIndex===RIBBON){
    trailVertices=Array.from(data);
    if(trailMode==='legacy'){data=new Float32Array(data);for(let i=0;i<data.length;i+=11){data[i+4]=1-data[i+4];data[i+10]=1-data[i+10];}}
   }
  }
  return upload(target,data,usage);
 };
 gl.drawArrays=(...args)=>{if(trailMode==='hidden'&&currentEffectIndex===RIBBON)return;return draw(...args);};
 '''.replace('RIBBON',str(ribbon)))
 frames={};suffix='packaged' if packaged else 'source'
 for mode in ['fixed','legacy','hidden']:
  js('effectUploadIndex=0;currentEffectIndex=-1;trailMode='+json.dumps(mode))
  command('render_preview',dict(preserveSimulation=True));frames[mode]=pixels()
  assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['ribbons']==d['ribbons']
  frames[mode].save(ROOT/('output/mothership-trail-'+suffix+'-'+mode+'.png'))
 vertices=json.loads(js('JSON.stringify(trailVertices)'))
 assert abs(vertices[-1])<1e-7,vertices[-1]  # newborn head V=0
 assert vertices[4]>.9,vertices[4]  # oldest tail approaches V=1
 # Compare the ribbon's red contribution over identical particles/ground.
 # The blue particle cores saturate blue already; red isolates the white streak.
 def contribution(frame):
  return [max(0,a[0]-b[0]) for a,b in zip(frame.get_flattened_data(),frames['hidden'].get_flattened_data())]
 contributions={k:contribution(frames[k]) for k in ['fixed','legacy']}
 assert sum(contributions['fixed'])>0 and sum(contributions['legacy'])>0
 # This camera projects positive Y (the older trail) rightwards.
 def centroid(values):return sum((i%frames['fixed'].width)*v for i,v in enumerate(values))/sum(values)
 centers={k:centroid(v) for k,v in contributions.items()}
 assert centers['fixed']<centers['legacy']-100,centers
 result=dict(passed=True,packaged=packaged,sequence='Stand',ribbonRedCentroidX=centers,
  headV=vertices[-1],tailV=vertices[4],unchangedSimulation=True,officialPixelParityVerified=False)
 (ROOT/('output/mothership-trail-'+suffix+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

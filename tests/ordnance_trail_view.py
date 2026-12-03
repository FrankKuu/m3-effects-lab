"""Length-cull missile regression in real WebGL."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('\nbaseline=')[0])
baseline='--baseline' in sys.argv
try:
 wait("!!window.lab&&typeof testTick==='function'")
 command('open_model',dict(path=str(ROOT/'reference-library/Assets/effects/terran/ordnancetowermissile/ordinancetowermissile.m3'),time=1.2))
 command('render_preview',dict(time=1.2,ground=True,camera=dict(yaw=0,pitch=.65,distance=4,target=[0,.5,.1])))
 d=json.loads(js('JSON.stringify(window.lab.diagnostics())'));s=state()
 assert d['webglError']==0 and not s['missingTextures'] and not s['playbackError']
 if not baseline:
  assert s['ribbonRevision']=='official-planar-trails-20261002'
  r=d['ribbons'][0];length=sum(math.dist(a,b) for a,b in zip(r['centerline'],r['centerline'][1:]))
  assert abs(length-1.5)<1e-6,length
  assert abs(r['lengthCulling']['ageScale']-2)<1e-5
  assert r['lengthCulling']['ages'][0]==1 and r['lengthCulling']['ages'][-1]==0
  js('''window.uploadedTrails=[];const gl=document.getElementById('canvas').getContext('webgl'),upload=gl.bufferData.bind(gl);
  gl.bufferData=(target,data,usage)=>{if(target===gl.ARRAY_BUFFER&&data instanceof Float32Array&&data.length%11===0)uploadedTrails.push(Array.from(data));return upload(target,data,usage);};''')
  command('render_preview',dict(preserveSimulation=True))
  vertices=json.loads(js('JSON.stringify(uploadedTrails)'))[-1]
  assert vertices[4]==vertices[10]==1 and vertices[-1]==0
  # Width also uses the normalized length age, not the original one-second lifespan.
  assert abs(math.dist(vertices[0:3],vertices[11:14])-.05)<1e-6
 suffix='before' if baseline else ('packaged' if packaged else 'source')
 pixels().save(ROOT/('output/ordnance-trail-'+suffix+'.png'))
 (ROOT/('output/ordnance-trail-'+suffix+'-validation.json')).write_text(json.dumps(dict(baseline=baseline,packaged=packaged,diagnostics=d),indent=2),encoding='utf-8')
 if not baseline:
  # Curved mouse-follow movement, including motion continuing beyond authored lifespan.
  js("document.getElementById('play').click()")
  for i in range(1,145):
   js("window.lab.command('set_model_position',"+json.dumps(dict(x=.3*math.sin(i/20),y=.3*math.cos(i/20)))+");testTick(1000/120)")
  js("document.getElementById('play').click()")
  moving=json.loads(js('JSON.stringify(window.lab.diagnostics())'))['ribbons'][0]
  moving_length=sum(math.dist(a,b) for a,b in zip(moving['centerline'],moving['centerline'][1:]))
  assert abs(moving_length-1.5)<1e-5,moving_length
  assert 5<moving['segments']<200,moving['segments']
  assert moving['lengthCulling']['ages'][0]==1 and moving['lengthCulling']['ages'][-1]==0
  result=dict(passed=True,packaged=packaged,staticLength=length,movingLength=moving_length,headV=0,tailV=1,officialPixelParityVerified=False)
  (ROOT/('output/ordnance-trail-'+suffix+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
  print(json.dumps(result))
 else:print(json.dumps(dict(baseline=True,packaged=packaged)))
finally:
 view.close();service.stop()

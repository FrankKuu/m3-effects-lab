"""Regression: concurrent high-priority UVs survive short Stand loops."""
from pathlib import Path
exec((Path(__file__).parent/'ground_view.py').read_text(encoding='utf-8').split('\ntry:\n')[0])
try:
 wait('!!window.lab')
 base=ROOT/'dist/M3EffectsLab/_internal' if packaged else ROOT
 if packaged:service.studio.root=(base/'creations').resolve()
 paths=[ROOT/'reference-library/Assets/effects/protoss/alarak_malash_storm/alarak_malash_storm.m3',base/'creations/Assets/effects/blue_malash_storm/blue_malash_storm.m3']
 rows=[]
 for path in paths:
  command('open_model',dict(path=str(path),sequence=1,time=0))
  # Capture uniforms actually sent to the mesh shader, not only diagnostics.
  js('''window.uvUploads=[];const gl=document.getElementById('canvas').getContext('webgl');
  if(!window.originalUVUniform){window.originalUVUniform=gl.uniform4fv.bind(gl);gl.uniform4fv=(loc,v)=>{if(v?.length===4)uvUploads.push(Array.from(v));return originalUVUniform(loc,v);};}''')
  for sequence in range(6):
   for t in [.25,1.25,7.25]:
    js('uvUploads=[]')
    command('render_preview',dict(sequence=sequence,time=t,ground=True,camera=dict(yaw=.8,pitch=1.,distance=15,target=[0,0,.3])))
    diag=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
    assert diag['webglError']==0 and not state()['playbackError'] and not state()['missingTextures']
    layer=next(l for l in diag['animation']['layers'] if l['material']=='01 - Default' and l['layer']=='emissiveLayer')
    expected=(t*1000%6666)/6666*8
    assert layer['track']=='GLstand_loop' and layer['global'],layer
    assert abs(layer['uvOffset'][1]-expected)<1e-4,(t,layer,expected)
    # This layer tiles 2x2: centered transform gives V translation -0.5-2*v.
    uploads=json.loads(js('JSON.stringify(uvUploads)'))
    assert any(abs(v[3]-(-.5-2*expected))<1e-4 and abs(v[1]-2)<1e-5 for v in uploads),(sequence,t,expected)
    rows.append(dict(model=path.name,sequence=sequence,time=t,uv=layer['uvOffset']))
    if sequence==2 and t in (.25,1.25):pixels().save(ROOT/f'output/global-stand-{path.stem}-{t}.png')
 result=dict(passed=True,packaged=packaged,samples=rows,officialParityVerified=False)
 (ROOT/('output/global-stand-'+('packaged' if packaged else 'source')+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=True,packaged=packaged,models=2,sequences=6,samples=len(rows))))
finally:
 view.close();service.stop()

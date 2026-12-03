"""Browse authored Sakura in real Qt WebGL and verify its motion and atlas."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
try:
 wait("!!window.lab&&typeof testTick==='function'&&document.querySelectorAll('.studio-card').length>=1")
 assert js("document.getElementById('studio-export').disabled")
 js("document.getElementById('tab-controls').click();document.querySelector('.studio-card').click()")
 wait("window.lab.studio.state().selected!==null&&!window.lab.studio.state().loading")
 s=state();d=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert s['playing'] and not s['missingTextures'] and not s['playbackError'] and d['webglError']==0
 assert s['model'].endswith('sakura_fall.m3') and s['sequence']==1
 assert js("document.getElementById('tab-controls').textContent")=='创作台'
 assert not js("document.getElementById('studio-pane').hidden")
 assert js("document.getElementById('model-controls').hidden")
 assert not js("document.getElementById('studio-export').disabled")
 initial=pixels();suffix='packaged' if packaged else 'source'
 initial.save(ROOT/('output/sakura-'+suffix+'.png'));view.grab().save(str(ROOT/('output/studio-'+suffix+'.png')))
 if not packaged:initial.resize((560,364),Image.Resampling.LANCZOS).save(ROOT/'creations/Assets/effects/sakura_fall/preview.png')
 e=d['emitters'][0];assert e['live']>=80,e
 assert e['sample']['velocity'][2]<-.5,e
 assert e['bounds']['max'][2]>4 and e['bounds']['min'][2]<3,e
 js("document.getElementById('play').click()")
 # Capture real uploaded flipbook UVs, not a separate frame calculator.
 js('''window.petalUploads=[];const gl=document.getElementById('canvas').getContext('webgl'),upload=gl.bufferData.bind(gl);
 gl.bufferData=(target,data,usage)=>{if(data instanceof Float32Array&&data.length>100&&data.length%11===0)petalUploads.push(Array.from(data));return upload(target,data,usage);};''')
 command('render_preview',dict(preserveSimulation=True))
 upload=json.loads(js('JSON.stringify(petalUploads.slice(-1)[0])'))
 uv={(round(upload[i+3],4),round(upload[i+4],4)) for i in range(0,len(upload),66)}
 assert len(uv)>=4,uv
 js("document.getElementById('play').click()")
 for i in range(60):js('testTick(1000/60)')
 after=state();assert after['time']>s['time']+.8 and not after['playbackError']
 js("document.getElementById('play').click()")
 assert sum(max(p)>8 for p in ImageChops.difference(initial,pixels()).get_flattened_data())>500
 js("document.getElementById('tab-library').click()")
 assert not js("document.getElementById('library-pane').hidden")
 js("document.getElementById('tab-controls').click()")
 assert js("document.querySelectorAll('.studio-card.selected').length")==1
 command('render_preview',dict(time=7))
 full=json.loads(js('JSON.stringify(petalUploads.slice(-1)[0])'))
 all_uv={(round(full[i+3],4),round(full[i+4],4)) for i in range(0,len(full),66)}
 assert len(all_uv)==9,all_uv
 # Freeze motion and emit a large sample to verify the actual renderer birth
 # volume, then compare with a zero-height disc. Reference files stay intact.
 original_inspect=service.inspect
 shape=4
 def inspect(path):
  r=original_inspect(path);p=r['particles'][0]
  p.update(emissionAreaType=shape,emissionRate=600,maxParticles=1000,emissionSpeed1=0,emissionSpeed2=0,zAcceleration=0,drag=0,lifespan1=2,lifespan2=2)
  return r
 service.inspect=inspect
 volumes=[]
 for shape in (4,5):
  command('open_model',dict(path=s['model'],sequence=1,time=1))
  command('render_preview',dict(time=1))
  buf=json.loads(js('JSON.stringify(petalUploads.slice(-1)[0])'))
  centers=[[(buf[i+k]+buf[i+22+k])/2 for k in range(3)] for i in range(0,len(buf),66)]
  assert len(centers)==600
  radii=[x*x+y*y for x,y,z in centers];zs=[p[2] for p in centers]
  assert max(radii)<=9.0001 and 3.8<sum(radii)/len(radii)<5.2
  if shape==4:assert 4.29<min(zs)<4.4 and 6.<max(zs)<6.11
  else:assert max(zs)-min(zs)<1e-5 and abs(zs[0]-5.2)<1e-5
  volumes.append(dict(shape=shape,samples=len(centers),zRange=[min(zs),max(zs)],maxRadius=math.sqrt(max(radii))))
 service.inspect=original_inspect
 command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.5))
 assert js("document.getElementById('studio-export').disabled")
 result=dict(passed=True,packaged=packaged,live=e['live'],sample=e['sample'],bounds=e['bounds'],uvCells=len(all_uv),birthVolumes=volumes,playingAfterSelection=s['playing'])
 (ROOT/('output/studio-'+suffix+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

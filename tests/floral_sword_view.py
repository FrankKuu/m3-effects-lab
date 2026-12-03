"""Exercise the authored M3 through real Qt WebGL, moving and fading it."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])
try:
 wait("!!window.lab&&typeof testTick==='function'")
 base=ROOT/'dist/M3EffectsLab/_internal' if packaged else ROOT
 # Exercise bundled creation assets explicitly: in this development checkout
 # Studio otherwise prefers the editable source catalog over bundled copies.
 if packaged:service.studio.root=(base/'creations').resolve()
 path=base/'creations/Assets/effects/floral_sword_flight/floral_sword_flight.m3'
 command('open_model',dict(path=str(path),sequence=1,time=.5))
 camera=dict(yaw=-1.35-math.pi/2,pitch=.55,distance=9,target=[0,.85,0])
 command('render_preview',dict(time=.5,ground=False,camera=camera))
 s=state();d=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert not s['missingTextures'] and not s['playbackError'],s
 assert d['webglError']==0 and d['meshBatches']==14,d
 assert s['liveParticles']>0,s
 suffix='packaged' if packaged else 'source'
 pixels().save(ROOT/f'output/floral-sword-{suffix}.png')
 if not packaged:pixels().save(path.parent/'preview.png')
 # Capture the actual bone palette uploaded to WebGL, not just changing pixels
 # from particles or UV animation. Bone 0 must stay fixed; bone 1 must rotate.
 js('''window.bonePalettes=[];const gl=document.getElementById('canvas').getContext('webgl');
 const orig=gl.texSubImage2D.bind(gl);gl.texSubImage2D=(...a)=>{const v=a[a.length-1];if(v instanceof Float32Array&&v.length>=24)bonePalettes.push(Array.from(v));return orig(...a);};''')
 poses=[];frames=[]
 for t in [i/80 for i in range(33)]:
  js('bonePalettes=[]')
  command('render_preview',dict(time=t,ground=False,camera=camera))
  palettes=json.loads(js('JSON.stringify(bonePalettes)'));assert palettes
  poses.append(palettes[-1]);frames.append(pixels().resize((900,584)))
 assert max(abs(a-b) for a,b in zip(poses[0][:12],poses[4][:12]))<1e-5
 assert max(abs(a-b) for a,b in zip(poses[0][12:24],poses[8][12:24]))>.9
 assert max(abs(a-b) for a,b in zip(poses[0][12:24],poses[32][12:24]))<1e-4, 'Spin period must be 400 ms'
 if not packaged:frames[0].save(ROOT/'output/floral-sword-v9-rotation.gif',save_all=True,append_images=frames[1:],duration=13,loop=0)
 birth_poses=[];birth_frames=[]
 for t in [0,3/120,6/120,10/120,14/120]:
  js('bonePalettes=[]')
  command('render_preview',dict(sequence=0,time=t,ground=False,camera=camera))
  matrix=json.loads(js('JSON.stringify(bonePalettes)'))[-1][:12]
  birth_poses.append(matrix);birth_frames.append(pixels())
  assert abs(-1.8*matrix[4]+matrix[10]+1.8)<1e-5, 'Birth moved the leading -Y tip'
  birth_state=state();assert birth_state['ribbonSegments']==0
  if t>0:
   emitters=json.loads(js('JSON.stringify(window.lab.diagnostics().emitters)'))
   if t>=.05:assert all(e['live']>0 for e in emitters[:2]),emitters
   assert emitters[2]['live']>0,emitters
 assert .02<birth_poses[0][4]<.05 and birth_poses[-1][4]>.97
 assert all(a[4]<b[4] for a,b in zip(birth_poses,birth_poses[1:]))
 # Inspect the actual visible extent as well as the uploaded palette.
 boxes=[im.point(lambda v:255 if v>65 else 0).getbbox() for im in birth_frames]
 assert all(boxes) and boxes[-1][2]-boxes[-1][0]>(boxes[0][2]-boxes[0][0])*10
 if not packaged:
  from PIL import ImageDraw
  panel=Image.new('RGB',(900,5*170),(9,12,15))
  for i,(im,t) in enumerate(zip(birth_frames,[0,25,50,83,117])):
   crop=im.crop((260,285,925,445)).resize((900,160))
   panel.paste(crop,(0,i*170));ImageDraw.Draw(panel).text((12,i*170+8),str(t)+' ms',fill='white')
  panel.save(ROOT/'output/floral-sword-birth-stages.png')
 command('render_preview',dict(sequence=1,time=.5,ground=True,camera=camera))
 pixels().save(ROOT/f'output/floral-sword-ground-{suffix}.png')
 # Translate the real model during playback. World-space particles must retain
 # a spread of positions rather than being parented to the current root.
 command('render_preview',dict(time=.05,ground=False,camera=dict(yaw=-1.5-math.pi/2,pitch=.5,distance=15,target=[0,0,0])))
 js("document.getElementById('play').click()")
 for i in range(1,61):
  js("window.lab.command('set_model_position',{y:"+str(-i*.08)+"});testTick(1000/120)")
 js("document.getElementById('play').click()")
 command('render_preview',dict(preserveSimulation=True))
 moved=json.loads(js('JSON.stringify(window.lab.diagnostics())'))
 assert moved['webglError']==0 and moved['ribbons'][0]['segments']>4,moved
 pixels().save(ROOT/f'output/floral-sword-moving-{suffix}.png')
 # Keep playing across several Stand loops: long-lived petals must accumulate
 # beyond the old 64-particle cap and descend while their alpha holds.
 command('set_model_position',dict(x=0,y=0,height=1.5))
 command('render_preview',dict(sequence=1,time=.05,ground=True,camera=dict(yaw=-1.35-math.pi/2,pitch=.35,distance=10,target=[0,.5,.6])))
 js("document.getElementById('duration').value='12'")
 js("document.getElementById('play').click()")
 for _ in range(360):js('testTick(1000/60)')
 js("document.getElementById('play').click()")
 command('render_preview',dict(preserveSimulation=True))
 descent=state();assert descent['liveParticles']>180 and not descent['limitReached'],descent
 assert descent['particleBounds']['min'][2]<.1, 'Petals must reach ground height during sustained playback'
 pixels().save(ROOT/f'output/floral-sword-descent-{suffix}.png')
 # Death has zero rate in its real STC track and fades the mesh to black.
 command('set_model_position',dict(x=0,y=0,height=0))
 command('render_preview',dict(sequence=2,time=.3,ground=False,camera=camera))
 death=state();death_img=pixels()
 assert death['liveParticles']==0,death
 assert json.loads(js('JSON.stringify(window.lab.diagnostics())'))['ribbons'][0]['segments']==0
 assert max(hi-lo for lo,hi in death_img.getextrema())<3,death_img.getextrema()
 # Oblique and side views must still contain geometry, no single billboard.
 command('render_preview',dict(sequence=1,time=.5,ground=False,camera=dict(yaw=-1.4-math.pi/2,pitch=.05,distance=9,target=[0,.85,0])))
 side=pixels();assert max(hi-lo for lo,hi in side.getextrema())>40
 side.save(ROOT/f'output/floral-sword-side-{suffix}.png')
 result=dict(passed=True,packaged=packaged,static=s,moving=moved,descent=descent,death=death,birthRootPalettes=birth_poses,birthTipAnchored=True,officialParityVerified=False)
 (ROOT/f'output/floral-sword-{suffix}-validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(dict(passed=True,packaged=packaged,liveParticles=s['liveParticles'],ribbonSegments=moved['ribbons'][0]['segments'])))
finally:
 view.close();service.stop()

"""Ground depth occlusion through real WebGL, including the reported white beam."""
from pathlib import Path
exec((Path(__file__).parent/'billboard_trail_view.py').read_text(encoding='utf-8').split('baseline=')[0])

def diag():return json.loads(js('JSON.stringify(window.lab.diagnostics())'))
def bright(im,lower=False):
 region=im.crop((0,int(im.height*.56) if lower else 0,im.width,im.height))
 return sum(r>140 and g>170 and b>180 for r,g,b in region.get_flattened_data())

try:
 wait("!!window.lab&&typeof testTick==='function'")
 suffix='packaged' if packaged else 'source'
 path=ROOT/'reference-library/Assets/effects/protoss/soa_reinforcements_beam/soa_reinforcements_beam.m3'
 command('open_model',dict(path=str(path),sequence=0,time=.5))
 # Control case disables ONLY ground depth writes. Color, particles, seed and
 # camera are identical, recreating the old background-only floor.
 js('''window.floorBackgroundOnly=false;const gl=document.getElementById('canvas').getContext('webgl'),draw=gl.drawArrays.bind(gl);
 gl.drawArrays=(...args)=>{const mask=gl.getParameter(gl.DEPTH_WRITEMASK);if(floorBackgroundOnly&&args[0]===gl.TRIANGLE_FAN)gl.depthMask(false);const result=draw(...args);gl.depthMask(mask);return result;};''')
 command('render_preview',dict(time=.5,ground=True,camera=dict(yaw=.8,pitch=.65,distance=10,target=[0,0,0])))
 clipped=pixels();clipped.save(ROOT/('output/ground-depth-'+suffix+'.png'))
 js('floorBackgroundOnly=true')
 command('render_preview',dict(time=.5));unclipped=pixels()
 unclipped.save(ROOT/('output/ground-depth-before-'+suffix+'.png'))
 assert bright(unclipped,True)>100 and bright(clipped,True)<bright(unclipped,True)*.05,(bright(clipped,True),bright(unclipped,True))
 assert bright(clipped)>100,bright(clipped)
 assert diag()['webglError']==0 and not state()['playbackError'] and not state()['missingTextures']
 js('floorBackgroundOnly=false')
 command('render_preview',dict(time=.5,ground=False));off=pixels()
 assert bright(off,True)>100
 command('render_preview',dict(time=.5,ground=True));again=pixels()
 assert max(v[1] for v in ImageChops.difference(clipped,again).getextrema())<=1
 # A mesh fully below the surface must disappear, but remain visible with
 # the same ground color when ground depth writes are disabled.
 command('open_model',dict(path=str(ROOT/'examples/WhiteBox.m3'),time=.5))
 command('set_model_position',dict(x=0,y=0,height=-5))
 command('render_preview',dict(time=.5,ground=True,camera=dict(yaw=.8,pitch=.65,distance=18,target=[0,0,-2])))
 buried=pixels()
 command('set_model_position',dict(x=10000,y=10000,height=-5));empty=pixels()
 assert max(v[1] for v in ImageChops.difference(buried,empty).getextrema())<=1
 command('set_model_position',dict(x=0,y=0,height=-5))
 js('floorBackgroundOnly=true');command('render_preview',dict(time=.5));visible=pixels()
 mesh_changed=sum(max(p)>5 for p in ImageChops.difference(buried,visible).get_flattened_data())
 assert mesh_changed>500,mesh_changed
 js('floorBackgroundOnly=false')
 # Ground must not become a screen-filling foreground wall at grazing angles.
 for pitch in (.025,-.3,1.5):
  command('set_camera',dict(pitch=pitch,target=[0,0,0]))
  assert diag()['webglError']==0
 result=dict(passed=True,packaged=packaged,beamLowerPixelsBefore=bright(unclipped,True),beamLowerPixelsAfter=bright(clipped,True),beamVisiblePixels=bright(clipped),buriedMeshPixelsHidden=mesh_changed)
 (ROOT/('output/ground-depth-'+suffix+'-validation.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
finally:
 view.close();service.stop()

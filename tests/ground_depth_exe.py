"""Run the published EXE twice and check the white beam's below-plane pixels."""
import json,math,subprocess,time
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
exe=ROOT/'dist/M3EffectsLab/M3EffectsLab.exe'
model=ROOT/'reference-library/Assets/effects/protoss/soa_reinforcements_beam/soa_reinforcements_beam.m3'
stamp=time.time_ns();rows=[]
for ground in (False,True):
 cmd=[str(exe),str(model),'--render',f'ground-depth-exe-{stamp}-{ground}.png','--time','.5','--diagnostics']
 if ground:cmd.append('--ground')
 run=subprocess.run(cmd,cwd=exe.parent,capture_output=True,text=True,encoding='utf-8',timeout=120)
 assert run.returncode==0,run.stderr+run.stdout
 r=json.loads(run.stdout);assert not r['missingTextures'] and not r['playbackError'] and r['diagnostics']['webglError']==0
 assert r['ground']==ground and r['groundRevision']=='depth-receiving-ground-20261002'
 im=Image.open(r['path']).convert('RGB');c=r['camera'];yaw,pitch,d=c['yaw'],c['pitch'],c['distance']
 eye=[c['target'][i]+d*v for i,v in enumerate((math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)))]
 delta=[-eye[0],-eye[1],-.01-eye[2]]
 forward=[(c['target'][i]-eye[i])/d for i in range(3)]
 up=[-math.sin(pitch)*math.cos(yaw),-math.sin(pitch)*math.sin(yaw),math.cos(pitch)]
 dot=lambda a,b:sum(x*y for x,y in zip(a,b))
 plane_row=(1-dot(delta,up)/dot(delta,forward)/math.tan(math.pi/8))*im.height/2
 lower=im.crop((0,max(0,min(im.height,int(plane_row)+20)),im.width,im.height))
 white=lambda image:sum(r>160 and g>190 and b>200 for r,g,b in image.get_flattened_data())
 rows.append(dict(ground=ground,planeRow=plane_row,lowerBeamPixels=white(lower),totalBeamPixels=white(im),path=r['path']))
assert rows[0]['lowerBeamPixels']>100,rows
assert rows[1]['lowerBeamPixels']<rows[0]['lowerBeamPixels']*.05,rows
assert rows[1]['totalBeamPixels']>100,rows
report=dict(passed=True,records=rows)
(ROOT/'output/ground-depth-exe-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))

"""Check actual mid-span beam pixels, so endpoint particles alone cannot pass."""
import math

def assert_beam_pixels(image,camera,ribbons):
 im=image.convert('RGB');w,h=im.size
 def dot(a,b):return sum(x*y for x,y in zip(a,b))
 def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
 def norm(a):return [v/math.sqrt(dot(a,a)) for v in a]
 a,b=camera['yaw'],camera['pitch'];offset=[math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]
 eye=[v+camera['distance']*offset[k] for k,v in enumerate(camera['target'])];forward=[-v for v in offset]
 right=norm(cross(forward,[0,0,1]));up=cross(right,forward);focal=h/(2*math.tan(math.pi/8));checks=[]
 for i in range(9,23,2):
  pos=ribbons[0]['centerline'][i];rel=[v-eye[k] for k,v in enumerate(pos)];depth=dot(rel,forward)
  assert depth>0
  x=round(w/2+focal*dot(rel,right)/depth);y=round(h/2-focal*dot(rel,up)/depth)
  assert 8<x<w-8 and 8<y<h-8,(x,y,w,h)
  lit=sum(max(im.getpixel((xx,yy)))>45 for yy in range(y-8,y+9) for xx in range(x-8,x+9))
  checks.append(dict(sample=i,pixel=[x,y],lit=lit))
 assert all(c['lit']>=3 for c in checks),checks
 return checks

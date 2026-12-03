// SC2Editor 96516: 1bdda50 (model transform), 1bda700 (triangle sample), 1c6e940 (skin).
const MESH_EMISSION_REVISION='official-mesh-emission-20261001';
const transform=(v,m)=>[m[0]*v[0]+m[4]*v[1]+m[8]*v[2]+m[12],m[1]*v[0]+m[5]*v[1]+m[9]*v[2]+m[13],m[2]*v[0]+m[6]*v[1]+m[10]*v[2]+m[14]];
function skinVertex(view,offset,firstBoneLookupIndex,palette){
 const v=[0,4,8].map(k=>view.getFloat32(offset+k,true)),out=[0,0,0];
 for(let j=0;j<4;j++){
  const weight=view.getUint8(offset+12+j);if(!weight)break;
  const m=palette[firstBoneLookupIndex+view.getUint8(offset+16+j)];if(!m)return null;
  const p=transform(v,m);for(let k=0;k<3;k++)out[k]+=p[k]*weight/255;
 }
 return out;
}
function barycentric(a,b,c,u,v){
 if(u+v>1){u=1-u;v=1-v;}const w=1-u-v;
 const ab=b.map((x,k)=>x-a[k]),ac=c.map((x,k)=>x-a[k]);
 const n=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]],length=Math.hypot(...n);
 return {pos:a.map((x,k)=>u*x+v*b[k]+w*c[k]),normal:length?n.map(x=>x/length):[0,0,1]};
}
function buildFaces(geometry,regionIndices){
 if(!geometry)return [];
 const out=[];
 for(const index of regionIndices||[]){const r=geometry.regions[index];if(!r)continue;
  for(let j=0;j+2<r.triangleIndicesCount;j+=3){const face=[0,1,2].map(k=>r.firstVertexIndex+geometry.triangles[r.firstTriangleIndex+j+k]);
   if(face.every(v=>v>=r.firstVertexIndex&&v<r.firstVertexIndex+r.verticesCount))out.push({region:index,vertices:face});
  }
 }
 return out;
}
function sampleMesh(geometry,faces,palette,random){
 if(!geometry||!faces.length)return null;
 const face=faces[Math.min(faces.length-1,Math.floor(random()*faces.length))],r=geometry.regions[face.region];
 const raw=geometry.vertices,view=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
 const vertices=face.vertices.map(i=>skinVertex(view,i*geometry.vertexSize,r.firstBoneLookupIndex,palette));
 if(vertices.some(v=>!v))return null;
 return barycentric(...vertices,random(),random());
}
module.exports={MESH_EMISSION_REVISION,skinVertex,barycentric,buildFaces,sampleMesh};

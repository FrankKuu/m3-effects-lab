const assert=require('node:assert/strict');
const {mat4}=require('gl-matrix');
const {cursorOnPlane,interpolatePosition}=require('../web/model-motion.cjs');
function camera(eye,target){const view=mat4.lookAt(mat4.create(),eye,target,[0,0,1]),proj=mat4.perspective(mat4.create(),Math.PI/4,1.6,.01,1000);return mat4.invert(mat4.create(),mat4.multiply(mat4.create(),proj,view));}
for(const eye of [[6,-8,10],[-7,5,4],[4,8,-6]]){
 const target=[1,2,1.5],inv=camera(eye,target),hit=cursorOnPlane(inv,0,0,1.5,eye,1000);
 assert(hit&&Math.hypot(...hit.map((v,k)=>v-target[k]))<.001);
}
const eye=[0,-10,0],inv=camera(eye,[0,0,0]);assert.equal(cursorOnPlane(inv,0,0,0,eye,100),null);
assert.equal(cursorOnPlane(inv,0,.5,-1,eye,100),null);
assert.equal(cursorOnPlane(camera([0,-10,10],[0,0,0]),0,0,0,[0,-10,10],1),null);
assert.deepEqual(interpolatePosition([0,0,0],[4,6,8],.5),[2,3,4]);
console.log('Mouse-plane projection, horizon/behind/remote rejection, and simulation interpolation passed');

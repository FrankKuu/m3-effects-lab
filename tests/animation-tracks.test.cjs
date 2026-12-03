const assert=require('node:assert/strict');
const {findTrack,trackFrame,installGlobalAnimation}=require('../web/animation-tracks.cjs');
const sd={keys:[0,10000],biggestKey:10000},container={sd:[sd],getValueUnsafe:(index,ref,time)=>time};
const channel=(name,ids,concurrent)=>({name,animRefs:Object.fromEntries(ids.map(id=>[id,[0,0]])),runsConcurrent:concurrent,sd:[container]});
const instance={sequence:0,frame:202,animationTime:1000,skeleton:{
 stg:[{name:'Stand',stcIndices:[0]},{name:'GLstand',stcIndices:[1]},{name:'Attack',stcIndices:[2]}],
 stc:[channel('Stand_full',[1],0),channel('GLstand_Loop',[1,2],1),channel('Attack_Loop',[3],1)]}};
assert.equal(findTrack(instance,1).stc.name,'Stand_full');
assert.equal(trackFrame(instance,findTrack(instance,1)),202);
assert.equal(findTrack(instance,2).stc.name,'GLstand_Loop');
assert.equal(trackFrame(instance,findTrack(instance,2)),1000);
assert.equal(findTrack(instance,3),null); // Never activate all concurrent actions.
instance.frame=0;instance.animationTime=1064;
assert.equal(trackFrame(instance,findTrack(instance,2)),1064); // Stand wraps, global keeps advancing.
instance.animationTime=10250;assert.equal(trackFrame(instance,findTrack(instance,2)),250);
installGlobalAnimation(instance);assert.equal(instance.skeleton.getValueUnsafe({animId:2}),250);
instance.skeleton.stc[0].priority=3;instance.skeleton.stc[1].priority=12;
assert.equal(findTrack(instance,1).stc.name,'GLstand_Loop');
assert.equal(instance.skeleton.getValueUnsafe({animId:1}),250);
instance.skeleton.stc[0].priority=15;
assert.equal(findTrack(instance,1).stc.name,'Stand_full');
instance.skeleton.stc[0].priority=12;
assert.equal(findTrack(instance,1).stc.name,'Stand_full'); // Equal priority is stable.
instance.skeleton.stc[2].priority=99;
assert.equal(findTrack(instance,3),null); // Priority cannot activate an idle group.
assert.equal(instance.skeleton.getValueUnsafe({animId:999,initValue:7}),7);
instance.sequence=-1;assert.equal(instance.skeleton.getValueUnsafe({animId:2,initValue:9}),9);
const {prepareColors,colorCurve}=require('../web/particle-color.cjs');
const colors=prepareColors([[255,255,255,0],[255,255,255,255],[255,255,255,0]],2,.996);
assert.equal(colors[1][3],3/255);
assert.equal(colorCurve(colors.map(c=>c[3]),.5,.1,0,2),1.5/255);
console.log('Global clock, local precedence, inactive concurrent groups, skeletal fallback and packed alpha passed.');

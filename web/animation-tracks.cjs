// The preview activates the model's GLStand alongside the selected sequence.
// Only that named global group is implicit; other concurrent action groups
// must not be enabled just because their STC has runsConcurrent set.
function findTrack(instance,animId){
  if(animId===0xffffffff||instance.sequence<0)return null;
  const {stg,stc}=instance.skeleton;
  const local=stg[instance.sequence],global=stg.find(g=>/^glstand$/i.test(g.name));
  let selected=null;
  for(const group of local===global?[local]:[local,global]){
    for(const idx of group?.stcIndices||[]){
      const channel=stc[idx],pair=channel.animRefs[animId];
      if(pair){const sd=channel.sd[pair[0]]?.sd[pair[1]];
        // Concurrent GLStand may override a local constant track (e.g.
        // Alarak storm: priority 12 vs 3). Equal priority keeps stable local
        // precedence. Only eligible groups participate, never idle actions.
        if(sd?.keys.length&&(!selected||(channel.priority??0)>(selected.stc.priority??0)))
          selected={stc:channel,sd,pair,global:group===global};}
    }
  }
  return selected;
}
function trackFrame(instance,track){
  let frame=track.global||track.stc.runsConcurrent?(instance.animationTime??0):instance.frame;
  if(track.stc.runsConcurrent&&track.sd.biggestKey>0)frame%=track.sd.biggestKey;
  return frame;
}
function installGlobalAnimation(instance){
  instance.skeleton.getValueUnsafe=function(ref){
    const track=findTrack(instance,ref.animId);
    return track?track.stc.sd[track.pair[0]].getValueUnsafe(track.pair[1],ref,trackFrame(instance,track),0):ref.initValue;
  };
}
module.exports={findTrack,trackFrame,installGlobalAnimation};

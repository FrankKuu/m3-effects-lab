// SC2Editor 96516: 15fe020 (stride), 15fe1a0 -> 15fd470 (offsets).
function vertexLayout(flags){
  let stride=0;const offsets=Array(23).fill(-1);
  const put=(slot,size)=>{offsets[slot]=stride;stride+=size;};
  if(flags&1)put(0,12);
  if(flags&0x80000000){offsets[22]=0;stride+=16;}
  else if(flags&2){offsets[1]=0;stride+=16;}
  if(flags&0x20)put(2,4);
  if(flags&0x40)put(3,4);
  if(flags&0x800080)put(4,flags&0x80?12:4);
  for(let i=0;i<5;i++)if(flags&(0x100<<i))put(5+i,4);
  for(let i=0;i<4;i++){
    if(flags&(0x2000<<i))put(10+i,8);
    else if(flags&(0x20000<<i))put(10+i,4);
  }
  if(flags&0x1200000)put(14,flags&0x200000?12:4);
  if(flags&0x2400000)put(15,flags&0x400000?12:4);
  for(let i=0;i<5;i++)if(flags&(0x4000000<<i))put(16+i,i<2?12:4);
  const uvOffsets=offsets.slice(10,14),uvSetCount=uvOffsets.reduce((n,x,i)=>x<0?n:i+1,0);
  return {stride,offsets,position:offsets[0],weights:offsets[2],bones:offsets[3],normal:offsets[4],color:offsets[6],uvOffsets,uvSetCount,tangent:offsets[14]};
}
module.exports={vertexLayout};

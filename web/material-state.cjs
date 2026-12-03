// Official CPU mappings: 1db49e0, 1c18bd0, 1c164a0; shader equations in MATERIAL_PARAMETERS.md.
const slots=['diffuseLayer','decalLayer','specularLayer','glossLayer','emissiveLayer','emissive2Layer','alphaMaskLayer','alphaMask2Layer','normalLayer','normalBlendMask1','normalBlendMask2','normalBlendNormal1','normalBlendNormal2','evioLayer','evioMaskLayer'];
// Reflection/projection coordinates require their own engine transforms. Do not
// substitute ordinary UVs for them when enabling a previously unsupported layer.
function environmentSupported(material){return ['evioLayer','evioMaskLayer'].every(slot=>{
 const l=material[slot]?.[0];return !active(l)||!!(l.flags&0x400)||[0,1,6,9,10].includes(l.uvSource??0);
});}
function active(layer){return !!layer && (!!(layer.flags&0x400)||!!layer.path);}
// Standard geometry pass, official 1c11fc0. Pre-v17 files have no visibility
// switch; unversioned synthetic materials retain their previous behavior.
function geometryVisible(material){return !!material&&(!(material._version>=17)||!!(material.flags&0x80000000));}
function channel(layer,slot,material){let n=layer?.colorChannelSetting??0;if(slot==='alphaMaskLayer'&&(n===0||n===1))n=2;if(slot==='specularLayer'&&material.specType!==1&&n===1)n=0;return n;}
function runtime(material,alpha=1,vertexAlpha=false){alpha=Math.fround(alpha);const fade=alpha<1||vertexAlpha;const mode=material.blendMode??0;return {mode:fade&&mode===0?1:fade&&mode===2?3:mode,alpha,cutout:material.cutoutThresh?Math.trunc(Math.max(1,Math.fround(material.cutoutThresh*alpha)))/255:0,modAlpha:mode===6||mode===7,blendAdd:mode===7};}
function layerValues(layer,slot,material,value){const f=layer?.flags||0;return {enabled:active(layer),constant:!!(f&0x400),channel:channel(layer,slot,material),invert:!!(f&16),clamp:!!(f&32)&&!!(f&192),multiply:f&64?value(layer.brightMult,1):1,add:f&128?value(layer.midtoneOffset,0):0,alpha:value(layer?.brightness,1),fresnel:layer?.fresnelType||0};}
module.exports={slots,active,channel,runtime,layerValues,environmentSupported,geometryVisible};

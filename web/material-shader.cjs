// Shader port of the documented official equations, with Lab lighting (not engine lighting).
const {slots}=require('./material-state.cjs');
const declarations=slots.map((_,i)=>`uniform sampler2D t${i};uniform Layer l${i};`).join('\n');
const layerFunctions=`
struct Layer {bool enabled;bool constant;vec4 color;float channel;float uv;vec4 uvRow0;vec4 uvRow1;vec4 atlas;bool invert;bool clampValue;vec3 multAddAlpha;vec4 fresnel;bool oneSided;float team;};
vec4 choose(vec4 c,float n){if(n==0.)c.a=1.;else if(n==2.)c=c.aaaa;else if(n==3.)c=c.rrrr;else if(n==4.)c=c.gggg;else if(n==5.)c=c.bbbb;return c;}
vec2 uvFor(Layer l){
#ifdef PARTICLE
 vec2 uv=l.uv==6.?v_particleUV:v_baseUV;
#else
 vec2 uv=v_uv[0].xy;if(l.uv==1.)uv=v_uv[0].zw;else if(l.uv==9.)uv=v_uv[1].xy;else if(l.uv==10.)uv=v_uv[1].zw;
#endif
 vec4 inputUV=vec4(uv,0.,1.);uv=vec2(dot(l.uvRow0,inputUV),dot(l.uvRow1,inputUV));
 return uv*l.atlas.zw+l.atlas.xy;
}
vec4 sampleRaw(sampler2D tex,Layer l){return l.constant?l.color:texture2D(tex,uvFor(l));}
vec4 layerColor(sampler2D tex,Layer l){
 vec4 raw=sampleRaw(tex,l);vec4 c=choose(raw,l.channel);c.a*=l.multAddAlpha.z;
 if(l.channel!=0.&&l.team>0.)c=vec4(mix(u_team,c.rgb,raw.a),1.);
 if(l.invert)c=1.-c;c=c*l.multAddAlpha.x+l.multAddAlpha.y;if(l.clampValue)c=clamp(c,0.,1.);
 if(l.fresnel.x!=0.){float d=dot(normalize(v_normal),normalize(v_eyeVec));float f=pow(max(l.oneSided?1.-clamp(-d,0.,1.):1.-abs(d),.0001),l.fresnel.y);if(l.fresnel.x==2.)f=1.-f;c*=clamp(f*l.fresnel.w+l.fresnel.z,0.,1.);}
 return c;
}
`;
const fragment=`
precision highp float;
#ifdef PROJECTOR
varying vec2 v_clip;
uniform mat4 u_inverseVP;uniform mat4 u_projectionInverse;
uniform vec3 u_projectionMin;uniform vec3 u_projectionMax;uniform vec3 u_camera;
uniform float u_groundZ;uniform float u_projectionAttenuation;uniform float u_projectionDepthScale;
vec2 v_particleUV;vec2 v_baseUV;vec4 v_vertexColor;vec3 v_normal;vec3 v_eyeVec;
#else
#ifdef PARTICLE
varying vec2 v_particleUV;varying vec2 v_baseUV;
#else
varying vec4 v_uv[2];varying vec3 v_halfVec;varying vec3 v_lightDir;
#endif
varying vec4 v_vertexColor;varying vec3 v_normal;varying vec3 v_eyeVec;
#endif
uniform vec3 u_team;uniform float u_alpha;uniform float u_cutout;
uniform bool u_vertexRGB;uniform bool u_vertexAlpha;uniform bool u_modAlpha;uniform bool u_blendAdd;uniform bool u_clampOutput;
uniform bool u_weightSourceAlpha;
uniform bool u_unlit;uniform float u_specularity;uniform float u_specMult;uniform float u_emisMult;uniform float u_emisOp;uniform float u_emis2Op;
uniform float u_envOp;uniform vec3 u_envFactors;
uniform bool u_normalBlend;uniform bool u_mask2;uniform vec4 u_factors;uniform vec4 u_factors2;
${layerFunctions}
${declarations}
vec3 combine(vec3 c,vec4 l,float op){if(op==0.)return c*l.rgb;if(op==1.)return c*l.rgb*2.;if(op==2.)return c+l.rgb*l.a;if(op==3.)return mix(c,l.rgb,l.a);if(op==4.||op==5.)return c+l.a*u_team;if(op==6.)return c+l.rgb;return c;}
bool directOp(float op){return op==0.||op==1.||op==3.;}
// psmaterial.fx ApplyEnv is distinct from CombineLayerColor (no MOD2X etc.).
vec3 applyEnv(vec3 c,vec3 e,vec4 mask,float op){if(op==0.)return c*e*mask.rgb;if(op==2.)return c+e*mask.rgb;if(op==3.)return mix(c,e,mask.a);return c;}
vec3 normalMap(sampler2D tex,Layer l){if(l.constant)return l.color.xyz;vec4 c=sampleRaw(tex,l);vec2 xy=c.ag*2.-1.;return vec3(xy,sqrt(max(0.,1.-dot(xy,xy))));}
void main(){
#ifdef PROJECTOR
 // splat.fx: reconstruct receiver position, clip in projector space,
 // then map box X/Y to U/V with V reversed.
 vec4 nearH=u_inverseVP*vec4(v_clip,-1.,1.),farH=u_inverseVP*vec4(v_clip,.5,1.);
 vec3 origin=nearH.xyz/nearH.w,ray=farH.xyz/farH.w-origin;
 if(abs(ray.z)<.000001)discard;
 float distanceToPlane=(u_groundZ-origin.z)/ray.z;if(distanceToPlane<0.)discard;
 vec3 world=origin+ray*distanceToPlane;
 vec3 local=(u_projectionInverse*vec4(world,1.)).xyz;
 if(any(lessThan(local,u_projectionMin))||any(greaterThan(local,u_projectionMax)))discard;
 v_baseUV=(local.xy-u_projectionMin.xy)/(u_projectionMax.xy-u_projectionMin.xy);
 v_baseUV.y=1.-v_baseUV.y;v_particleUV=v_baseUV;
 float halfHeight=(u_projectionMax.z-u_projectionMin.z)*.5*u_projectionDepthScale;
 float height=abs(local.z-(u_projectionMax.z+u_projectionMin.z)*.5)*u_projectionDepthScale;
 float attenuation=1.;
 // 1ca7e60 + common.fx SplatAttenuationProjector.
 if(u_projectionAttenuation>=.001){
  float minHeight=u_projectionAttenuation>.0001?halfHeight*(1.-1./u_projectionAttenuation):halfHeight;
  attenuation=clamp((halfHeight-height)/max(halfHeight-minHeight,.001),0.,1.);
 }
 v_vertexColor=vec4(1.,1.,1.,attenuation);v_normal=vec3(0.,0.,1.);v_eyeVec=world-u_camera;
#endif
 vec3 n=normalize(v_normal);
 if(l8.enabled)n=normalMap(t8,l8);
 if(u_normalBlend&&l9.enabled){float b=dot(layerColor(t9,l9),u_factors);if(u_mask2&&l10.enabled)b+=dot(layerColor(t10,l10),u_factors2);b=clamp(b,-1.,1.);b*=abs(b);vec3 bn=n;if(b<0.&&l11.enabled)bn=normalMap(t11,l11);else if(b>=0.&&l12.enabled)bn=normalMap(t12,l12);n=normalize(mix(n,bn,abs(b)));}
 vec3 diffuse=vec3(0.);if(l0.enabled)diffuse=combine(diffuse,layerColor(t0,l0),2.);if(l1.enabled)diffuse=combine(diffuse,layerColor(t1,l1),3.);
 vec3 rgb=diffuse;vec3 lightDiffuse=vec3(1.);vec3 lightSpecular=vec3(0.);
#ifndef PARTICLE
 if(!u_unlit){float lambert=max(dot(normalize(n),normalize(v_lightDir)),0.);lightDiffuse=vec3(.18+lambert);rgb=diffuse*lightDiffuse;float exponent=u_specularity;if(l3.enabled){float a=layerColor(t3,l3).a;exponent*=a*a;}lightSpecular=vec3(pow(max(dot(normalize(v_halfVec),normalize(n)),.000001),max(exponent,.000001)))*u_specMult*lambert;if(l2.enabled)rgb+=layerColor(t2,l2).rgb*lightSpecular;}
#endif
 vec3 emissive=vec3(0.);bool added=false;
 if(l4.enabled){vec4 e=layerColor(t4,l4);if(directOp(u_emisOp))rgb=combine(rgb,e,u_emisOp);else{emissive=combine(emissive,e,u_emisOp);added=true;}}
 if(l5.enabled){vec4 e=layerColor(t5,l5);if(!added&&directOp(u_emis2Op))rgb=combine(rgb,e,u_emis2Op);else{emissive=combine(emissive,e,u_emis2Op);added=true;}}
 if(added)rgb+=emissive*u_emisMult;
 // Official order: emissive, environment, vertex tint, final alpha/blend.
 if(l13.enabled){vec4 e=layerColor(t13,l13);vec4 mask=vec4(e.a);
  if(l14.enabled){mask=layerColor(t14,l14);if(l14.channel==1.)mask.rgb*=mask.a;mask*=e.a;}
  rgb=applyEnv(rgb,e.rgb*(u_envFactors.x+lightDiffuse*u_envFactors.y+lightSpecular*u_envFactors.z),mask,u_envOp);
 }
 if(u_vertexRGB)rgb*=clamp(v_vertexColor.rgb,0.,1.);
 float a=u_alpha;if(u_vertexAlpha)a*=clamp(v_vertexColor.a,0.,1.);float fade=a;
 if(l6.enabled)a*=layerColor(t6,l6).a;if(l7.enabled)a*=layerColor(t7,l7).a+1e-8;
 if(!u_blendAdd)fade=a;if(u_modAlpha)rgb*=fade;
 if(u_cutout>0.&&a<u_cutout)discard;
 vec4 result=vec4(rgb,a);if(u_clampOutput)result=clamp(result,0.,1.);
 // Preserve radiance >1 through SRC_ALPHA blending on the Lab's normalized target.
 // Move that RGB source factor here, before WebGL clamps the fragment output.
 // Destination factor and alpha-channel equation remain unchanged; this is not full HDR.
 if(u_weightSourceAlpha)result.rgb*=clamp(result.a,0.,1.);
 gl_FragColor=result;
}`;
module.exports={fragment,layerFunctions};

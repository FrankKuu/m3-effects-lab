const assert=require('node:assert/strict'),fs=require('node:fs');
const ts=require('typescript');
require.extensions['.ts']=(module,file)=>module._compile(ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText,file);
const ParserRegion=require('../vendor/viewer/src/parsers/m3/region.ts').default;
const Region=require('../vendor/viewer/src/viewer/handlers/m3/region.ts').default;
const Stream=require('../vendor/viewer/src/common/binarystream.ts').default;
const vertex=require('../vendor/viewer/src/viewer/handlers/m3/shaders/standard.vert.ts').default;
function parse(version,mult,offset){const data=new ArrayBuffer(48),v=new DataView(data);v.setFloat32(40,mult,true);v.setFloat32(44,offset,true);const r=new ParserRegion();r.load(new Stream(data),version,[]);return r;}
const uniforms={},gl={uniform2f:(n,x,y)=>uniforms[n]=[x,y],uniform1i:(n,x)=>uniforms[n]=x,uniform1f:(n,x)=>uniforms[n]=x,drawElements:()=>{}};
const shader={uniforms:new Proxy({},{get:(_,k)=>k})},model={viewer:{gl}};
const fixture=[];
for(const [version,mult,offset] of [[5,.5083333253860474,.5083333253860474],[5,2,-.5],[4,99,99],[3,99,99],[5,.25,.75]]){
 const p=parse(version,mult,offset);assert.equal(p.uvwMult,version>=5?mult:16);assert.equal(p.uvwOffset,version>=5?offset:0);
 const r=new Region(model,p,new Uint16Array(0),new Uint16Array(0),0);r.render(shader);
 assert.deepEqual(uniforms.u_uvRangeOffset,[p.uvwMult,p.uvwOffset]);assert.equal(uniforms.u_regionUV,version>=5?1:0);
 fixture.push({version,mult:p.uvwMult,offset:p.uvwOffset});
}
if(process.argv.includes('--gpu'))console.log(JSON.stringify({vertex,fixture}));else console.log('REGN v3/v4/v5 parsing and per-draw UV binding regressions passed');

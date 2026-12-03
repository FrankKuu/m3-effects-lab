function(data){try{
 const canvas=document.createElement('canvas');canvas.width=4;canvas.height=4;const gl=canvas.getContext('webgl'),program=gl.createProgram();
 function shader(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(program,s);}
 shader(gl.VERTEX_SHADER,'#define EXPLICITUV3\n'+data.vertex);
 shader(gl.FRAGMENT_SHADER,`precision highp float;varying vec4 v_uv[2];uniform int slot;void main(){vec2 uv=v_uv[0].xy;if(slot==1)uv=v_uv[0].zw;else if(slot==2)uv=v_uv[1].xy;else if(slot==3)uv=v_uv[1].zw;gl_FragColor=vec4(uv*.2+.3,0.,1.);}`);
 gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));gl.useProgram(program);
 const loc=n=>gl.getUniformLocation(program,n),b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),gl.STATIC_DRAW);
 const a=gl.getAttribLocation(program,'a_position');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,0,0);
 const identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1];gl.uniformMatrix4fv(loc('u_VP'),false,identity);gl.uniformMatrix4fv(loc('u_MV'),false,identity);
 const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([0,0,0,255]));gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
 let maxError=0,cases=0;
 const values=[-32768,-32767,-16384,0,2048,16384,32767];
 for(const r of data.fixture){
  gl.uniform1i(loc('u_regionUV'),r.version>=5?1:0);gl.uniform2f(loc('u_uvRangeOffset'),r.mult,r.offset);
  for(let stream=0;stream<4;stream++)for(let k=0;k<values.length;k++){
   const raw=[values[k],values[(k+2)%values.length]];gl.uniform1i(loc('slot'),stream);
   for(let j=0;j<4;j++)gl.vertexAttrib2f(gl.getAttribLocation(program,'a_uv'+j),...(j===stream?raw:[0,0]));
   gl.drawArrays(gl.TRIANGLES,0,3);const out=new Uint8Array(4);gl.readPixels(1,1,1,1,gl.RGBA,gl.UNSIGNED_BYTE,out);
   const expected=raw.map(v=>r.version>=5?Math.max(-1,v/32767)*r.mult+r.offset:v/2048).map(v=>Math.round(Math.max(0,Math.min(1,v*.2+.3))*255));
   maxError=Math.max(maxError,...expected.map((v,i)=>Math.abs(v-out[i])));cases++;
  }
 }
 const error=gl.getError();if(error)throw Error('WebGL '+error);return {cases,maxError};
}catch(e){return {error:String(e)}}}

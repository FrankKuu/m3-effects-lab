function(data){try{
 const canvas=document.createElement('canvas');canvas.width=4;canvas.height=4;
 const gl=canvas.getContext('webgl'),program=gl.createProgram();
 function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(program,s);}
 shader(gl.VERTEX_SHADER,`attribute vec2 p;varying vec4 v_uv[2];varying vec3 v_halfVec;varying vec3 v_lightDir;varying vec4 v_vertexColor;varying vec3 v_normal;varying vec3 v_eyeVec;void main(){gl_Position=vec4(p,0.,1.);v_uv[0]=vec4(.2,.35,0.,0.);v_uv[1]=vec4(0.);v_halfVec=vec3(0.,0.,1.);v_lightDir=v_halfVec;v_normal=v_halfVec;v_eyeVec=v_halfVec;v_vertexColor=vec4(1.);}`);
 shader(gl.FRAGMENT_SHADER,data.fragment);gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));gl.useProgram(program);
 const loc=n=>gl.getUniformLocation(program,n),buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
 const attr=gl.getAttribLocation(program,'p');gl.enableVertexAttribArray(attr);gl.vertexAttribPointer(attr,2,gl.FLOAT,false,0,0);
 const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);const pixels=new Uint8Array(64*64*4);
 for(let y=0;y<64;y++)for(let x=0;x<64;x++)pixels.set([x*4,y*4,0,255],(y*64+x)*4);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,64,64,0,gl.RGBA,gl.UNSIGNED_BYTE,pixels);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 gl.uniform1i(loc('l0.enabled'),1);gl.uniform1i(loc('u_unlit'),1);gl.uniform1f(loc('u_alpha'),1);gl.uniform3f(loc('l0.multAddAlpha'),1,0,1);gl.uniform4f(loc('l0.atlas'),0,0,1,1);
 let maxError=0;
 for(const row of data.cases){gl.uniform4fv(loc('l0.uvRow0'),row.rows[0]);gl.uniform4fv(loc('l0.uvRow1'),row.rows[1]);gl.drawArrays(gl.TRIANGLES,0,3);const out=new Uint8Array(4);gl.readPixels(1,1,1,1,gl.RGBA,gl.UNSIGNED_BYTE,out);
  const m=row.matrix,uv=[m[0]*.2+m[4]*.35+m[12],m[1]*.2+m[5]*.35+m[13]],expected=uv.map(v=>Math.round(Math.max(0,Math.min(63,v*64-.5))*4));
  maxError=Math.max(maxError,...expected.map((v,k)=>Math.abs(v-out[k])));
 }
 const error=gl.getError();if(error)throw Error('WebGL '+error);
 return {cases:data.cases.length,maxError};
}catch(e){return {error:String(e)}}}

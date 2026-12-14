// The film's GLSL in WebGL 2. World units are metres. Z is up.
const {sin,cos,tan,PI,hypot,min,max,atan2}=Math
const plus=(a,b)=>a.map((x,i)=>x+b[i]), mul=(a,s)=>a.map(x=>x*s), sub=(a,b)=>plus(a,mul(b,-1))
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d],unit=a=>mul(a,1/hypot(...a)),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
const clamp=(x,a,b)=>min(b,max(a,x))
const light=unit([.235,1,.236])
const transpose=rows=>rows[0].flatMap((_,j)=>rows.map(r=>r[j]))
const view=(c,ratio,ref)=>{
 const eye=c.slice(0,3),d=unit(sub(c.slice(3,6),eye)),x=unit(cross(d,[0,0,1])),y=cross(x,d)
 const q=tan(c[6]*PI/360),s=q/ratio
 const mat=[mul(x,1/q),mul(y,1/s),mul(d,1.000018),d].map((v,i)=>[...v,-dot(v,eye)-(i===2?.12:0)])
 const ray=[mul(x,q),mul(y,s),d]
 if(ref){
  mat.forEach(v=>v[2]*=-1);mat[1]=mul(mat[1],-1)
  ray.forEach(v=>v[2]*=-1);ray[1]=mul(ray[1],-1);eye[2]*=-1
 }
 return [transpose(mat),ray.flat(),eye]
}
async function resource(path,bin=false){
 const r=await fetch(path)
 if(!r.ok)throw Error(path+' · '+r.status)
 return bin?r.arrayBuffer():r.text()
}
async function renderer(canvas,progress){
 const g=canvas.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'high-performance'})
 if(!g||!window.DecompressionStream)throw Error('请用支持 WebGL 2 和 gzip 解压的浏览器打开。')
 let count=0
 const chunks=await Promise.all([0,1,2,3,4].map(async i=>{
  let b=await resource('ridge-0'+i,true);progress(++count);return b
 }))
 const [buf,meta,noise,common,vs,fs,sv,sf]=await Promise.all([new Response(new Blob(chunks).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),resource('scene.json').then(JSON.parse),resource('grain.bin',true),...['common.glsl','main.vert','main.frag','sky.vert','sky.frag'].map(x=>resource(x))])
 let v=0,f=0,p=0
 const verts=new Float32Array(meta.reduce((s,m)=>s+m[1],0)*14),inds=new Uint32Array(meta.reduce((s,m)=>s+m[2],0)*3)
 let trees=[],far=[]
 for(let [name,n,k] of meta){
  verts.set(new Float32Array(buf,p,n*14),v*14);p+=n*56
  const arr=new Uint32Array(buf,p,k*3)
  if(/满山/.test(name))trees=[f,k*3]
  if(/峡尽处/.test(name))far.push([f,k*3])
  for(let a=0;a<arr.length;a++)inds[f++]=arr[a]+v
  v+=n;p+=k*12
 }
 if(p!==buf.byteLength)throw Error('山体数据长度不符')
 function program(vert,frag){
  const h=g.createProgram()
  for(const [type,code] of [[g.VERTEX_SHADER,vert],[g.FRAGMENT_SHADER,frag]]){
   const a=g.createShader(type)
   g.shaderSource(a,'#version 300 es\nprecision highp float;\n'+code);g.compileShader(a)
   if(!g.getShaderParameter(a,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(a))
   g.attachShader(h,a)
  }
  g.linkProgram(h)
  if(!g.getProgramParameter(h,g.LINK_STATUS))throw Error(g.getProgramInfoLog(h))
  let u={}
  return {use:()=>g.useProgram(h),loc:key=>u[key]??=g.getUniformLocation(h,key),at:key=>g.getAttribLocation(h,key)}
 }
 const geo=program(vs.replace('out float type','flat out float type'),common+fs.replace('in float type','flat in float type').replace('p.z-.00049','p.z-.00193')),sky=program(sv,common+sf)
 const shadow=program('in vec3 pos;uniform mat4 lamp;void main(){gl_Position=lamp*vec4(pos,1.);}','out vec4 col;void main(){col=vec4(1.);}')
 const vb=g.createBuffer(),ib=g.createBuffer()
 g.bindBuffer(g.ARRAY_BUFFER,vb);g.bufferData(g.ARRAY_BUFFER,verts,g.STATIC_DRAW)
 g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,ib);g.bufferData(g.ELEMENT_ARRAY_BUFFER,inds,g.STATIC_DRAW)
 function layout(prog){
  const a=g.createVertexArray();g.bindVertexArray(a);g.bindBuffer(g.ARRAY_BUFFER,vb);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,ib)
  for(const [id,n,offset] of [['pos',3,0],['norm',3,12],['tint',3,24],['kind',1,36],['bend',1,40],['root',3,44]]){
   let i=prog.at(id);if(i<0)continue
   g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,g.FLOAT,false,56,offset)
  }return a
 }
 const va=layout(geo),sh=layout(shadow)
 function texture(i,filter){
  g.activeTexture(g.TEXTURE0+i);let tex=g.createTexture()
  g.bindTexture(g.TEXTURE_2D,tex)
  for(let param of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,param,filter)
  for(let param of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,param,i?g.CLAMP_TO_EDGE:g.REPEAT)
  return tex
 }
 const tex=texture(0,g.LINEAR)
 g.texImage2D(g.TEXTURE_2D,0,g.RGBA,512,512,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(noise))
 g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR)
 const x=unit(cross(light,[0,0,1]))
 const lamp=transpose([...([mul(x,.1),mul(cross(x,light),.1),mul(light,-1/15)].map(v=>[...v,-v[2]*48])),[0,0,0,1]])
 const fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb)
 const dep=texture(2,g.NEAREST)
 g.texImage2D(g.TEXTURE_2D,0,g.DEPTH_COMPONENT24,2048,2048,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null)
 g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,dep,0)
 g.drawBuffers([g.NONE]);g.readBuffer(g.NONE)
 g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL)
 g.viewport(0,0,2048,2048);g.clear(g.DEPTH_BUFFER_BIT)
 shadow.use();g.uniformMatrix4fv(shadow.loc('lamp'),false,lamp);g.bindVertexArray(sh)
 g.drawElements(g.TRIANGLES,f,g.UNSIGNED_INT,0)
 geo.use();g.uniformMatrix4fv(geo.loc('lamp'),false,lamp);g.uniform1i(geo.loc('shade'),2)
 sky.use();g.uniform1i(sky.loc('refl'),1)
 const mirror=g.createFramebuffer(),image=texture(1,g.LINEAR),rb=g.createRenderbuffer()
 let old=''
 function render(c,t,lite,second=null){
  const tall=canvas.clientWidth<canvas.clientHeight
  const k=min(devicePixelRatio,lite?.8:1.65,(lite?880:2048)/max(canvas.clientWidth,canvas.clientHeight))
  let w=max(4,Math.round(canvas.clientWidth*k)),h=max(4,Math.round(canvas.clientHeight*k))
  const sw=second&&!tall?w>>1:w,sh=second&&tall?h>>1:h
  const ratio=sw/sh
  const mw=max(2,sw/3|0),mh=max(2,sh/3|0)
  if(old!==w+'x'+h+'-'+!!second){
   old=w+'x'+h+'-'+!!second;canvas.width=w;canvas.height=h
   g.bindFramebuffer(g.FRAMEBUFFER,mirror);g.bindTexture(g.TEXTURE_2D,image)
   g.texImage2D(g.TEXTURE_2D,0,g.RGBA,mw,mh,0,g.RGBA,g.UNSIGNED_BYTE,null)
   g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,image,0)
   g.bindRenderbuffer(g.RENDERBUFFER,rb);g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT24,mw,mh)
   g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,rb)
  }
  let ii=0
  for(let camera of (second?[c,second]:[c])){
  for(let ref of [true,false]){
   const [m,r,e]=view(camera,ratio,ref)
   g.bindTexture(g.TEXTURE_2D,ref?tex:image)
   g.bindFramebuffer(g.FRAMEBUFFER,ref?mirror:null)
   let ox=ref||tall?0:ii*sw,oy=ref||!tall||!second?0:(1-ii)*sh
   g.viewport(ox,oy,ref?mw:sw,ref?mh:sh);g.enable(g.SCISSOR_TEST);g.scissor(ox,oy,ref?mw:sw,ref?mh:sh);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT)
   for(let a of [geo,sky]){
    a.use();g.uniform1f(a.loc('t'),t);g.uniform1i(a.loc('reflected'),+ref)
    g.uniform3fv(a.loc('light'),light);g.uniform3fv(a.loc('eye'),e)
    if(a===geo){
     g.bindVertexArray(va);g.uniformMatrix4fv(a.loc('matrix'),false,m)
     let skip=lite?[trees,...far.slice(1)]:[],last=0
     for(let [start,len] of skip){g.drawElements(g.TRIANGLES,start-last,g.UNSIGNED_INT,last*4);last=start+len}
     g.drawElements(g.TRIANGLES,f-last,g.UNSIGNED_INT,last*4)
    }else{
     g.bindVertexArray(null);g.uniformMatrix3fv(a.loc('ray'),false,r)
     g.drawArrays(g.TRIANGLES,0,3)
    }
   }
  }
  ii++
  }
  g.disable(g.SCISSOR_TEST)
 }
 return render
}

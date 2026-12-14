import moderngl as gl, numpy as np,json,gzip,time,sys,os
from PIL import Image
from math import *
A=np.array
def unit(v):return v/np.linalg.norm(v)
def camera(a,b,fov,aspect,ref=False):
 d=unit(A(b)-a);x=unit(np.cross(d,[0,0,1]));y=np.cross(x,d);q=tan(radians(fov*.5));s=q/aspect
 r=np.stack([x*q,y*s,d]).T
 m=np.eye(4);m[:3,:3]=np.stack([x/q,y/s,d]);m[:3,3]=-m[:3,:3]@a;m[3]=m[2];m[2]*=1.000018;m[2,3]-=.12
 if ref:m[:,2]*=-1;m[1]*=-1;r[2]*=-1;r[:,1]*=-1
 return m,r
def read():
 f=gzip.open('gorge.gz','rb')
 for name,n,k in json.load(open('scene.json')):
  yield name,np.frombuffer(f.read(n*56),'f').reshape(-1,14),np.frombuffer(f.read(k*12),'I').reshape(-1,3)
def init(w,h,samples=0):
 global ctx,light,mat,sky,main,terrain,bg,screen,mirror,tmp,img,depth
 ctx=gl.create_standalone_context(backend='egl');light=unit(A([.235,1,.236]))
 def prog(s):
  prefix='#version 330\n'
  vert=open(s+'.vert').read()
  frag=open('common.glsl').read()+open(s+'.frag').read()
  if s=='main':
   # Keep per-object IDs constant across a triangle and match the WebGL shadow bias.
   vert=vert.replace('out float type','flat out float type')
   frag=frag.replace('in float type','flat in float type').replace('p.z-.00049','p.z-.00193')
  return ctx.program(vertex_shader=prefix+vert,fragment_shader=prefix+frag)
 sky=prog('sky'); main=prog('main')
 data=list(read());v=np.concatenate([b for _,b,c in data]);i=np.concatenate([c+int(j) for (_,b,c),j in zip(data,np.cumsum([0]+[len(b) for a,b,c in data]))]).astype('I')
 buf=ctx.buffer(v);idx=ctx.buffer(i)
 terrain=ctx.vertex_array(main,[(buf,'3f 3f 3f 1f 1f 3f','pos','norm','tint','kind','bend','root')],idx)
 bg=ctx.vertex_array(sky,[])
 grain=ctx.texture((512,512),4,open('grain.bin','rb').read());grain.build_mipmaps();grain.use(0)
 mat=np.eye(4);x=unit(np.cross(light,[0,0,1]));mat[:3,:3]=np.stack([x/10,np.cross(x,light)/10,-light/15]);mat[:3,3]=-mat[:3,:3]@[0,0,48]
 shadow=ctx.program(vertex_shader='#version 330\nin vec3 pos;uniform mat4 lamp;void main(){gl_Position=lamp*vec4(pos,1.);}',fragment_shader='#version 330\nvoid main(){}')
 vao=ctx.vertex_array(shadow,[(buf,'3f 44x','pos')],idx)
 depth=ctx.depth_texture((2048,2048));depth.compare_func='';tmp=ctx.framebuffer(depth_attachment=depth);tmp.use();tmp.clear();ctx.enable(gl.DEPTH_TEST);shadow['lamp'].write(mat.T.astype('f').tobytes());vao.render();depth.use(2)
 main['lamp'].write(mat.T.astype('f').tobytes());main['shade']=2;sky['refl']=1
 size=(w//3,h//3);img=ctx.texture(size,3);img.repeat_x=img.repeat_y=False
 mirror=ctx.framebuffer(img,ctx.depth_renderbuffer(size));screen=ctx.simple_framebuffer((w,h),samples=samples)
 tmp=ctx.simple_framebuffer((w,h)) if samples else screen
 ctx.depth_func='<='
def draw(cam,t):
 w,h=screen.size;a=A(cam[:3]);b=A(cam[3:6])
 for ref,target in [(True,mirror),(False,screen)]:
  target.use();target.clear()
  m,r=camera(a,b,cam[6],w/h,ref)
  for p in [main,sky]:
   p['eye']=tuple(a*[1,1,-1 if ref else 1]);p['t']=t;p['light']=tuple(light);p['reflected']=ref
  main['matrix'].write(m.T.astype('f').tobytes());sky['ray'].write(r.T.astype('f').tobytes())
  if not ref:img.use(1)
  terrain.render();bg.render(vertices=3)
 if tmp!=screen:ctx.copy_framebuffer(tmp,screen)
 return tmp.read(components=3)
if __name__=='__main__':
 w=int(sys.argv[1]);h=w*9//16;init(w,h,int(sys.argv[2]))
 for i,c in enumerate(json.loads(sys.argv[3])):
  start=time.time();raw=draw(c,c[7]);print(i,time.time()-start)
  Image.frombytes('RGB',(w,h),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('../p%d.png'%i)

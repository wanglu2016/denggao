"""blender -b --factory-startup -Y --python-exit-code 1 -P src/blend.py"""
import bpy as B, numpy as np, json, gzip,math, os
from mathutils import Vector
from math import sin,cos,pi,tan,radians
B.ops.wm.read_factory_settings(use_empty=True);S=B.context.scene;S.name='登高 · 夔州'
D=B.data;A=np.array
S.frame_start=1;S.frame_end=1440;S.render.fps=24;S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True
S.render.filepath='//frames/DG-';S.render.use_sequencer=False
S.world=D.worlds.new('江天');S.world.use_nodes=True;W=S.world.node_tree
W.nodes['Background'].inputs[0].default_value=(.79,.71,.61,1)
W.nodes['Background'].inputs[1].default_value=.75
sun=D.lights.new('斜照','SUN');sun.energy=6;sun.color=(1,.684,.385);sun.angle=.052
collections={}
def put(o,g):
 if g not in collections:
  col=D.collections.new(g);S.collection.children.link(col);collections[g]=col
 collections[g].objects.link(o);return o
lo=put(D.objects.new('秋日',sun),'09 天光');lo.location=(6,33,56);lo.rotation_euler=Vector((-.235,-1,-.236)).to_track_quat('-Z','Y').to_euler()
def mat(name):
 m=D.materials.new(name);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links.new
m,n,link=mat('石青 · 顶点色与江雾');bs=n['Principled BSDF'];bs.location=(250,0);n['Material Output'].location=(570,0)
c=n.new('ShaderNodeVertexColor');c.layer_name='秋色';c.location=(-760,40)
depth=n.new('ShaderNodeCameraData');depth.location=(-740,-235)
f=n.new('ShaderNodeMapRange');f.location=(-495,-207);f.inputs[2].default_value=1350;f.inputs[4].default_value=.95
link(depth.outputs['View Distance'],f.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.location=(-170,0);mix.inputs[2].default_value=(.75,.68,.56,1)
link(f.outputs[0],mix.inputs[0]);link(c.outputs[0],mix.inputs[1]);link(mix.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.82
bs.inputs['Emission Color'].default_value=(.86,.71,.57,1);link(f.outputs[0],bs.inputs['Emission Strength'])
S.view_settings.view_transform='AgX'
def obj(name,pts,faces,colors,g,smooth=True):
 mesh=D.meshes.new(name);mesh.from_pydata(pts.tolist(),[],faces.tolist());mesh.update()
 if smooth:mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
 att=mesh.color_attributes.new(name='秋色',type='BYTE_COLOR',domain='POINT')
 att.data.foreach_set('color_srgb',np.ascontiguousarray(np.column_stack((np.clip(colors,0,1),np.ones(len(pts)))),dtype=np.float32).ravel())
 mesh.materials.append(m);return put(D.objects.new(name,mesh),g)
def key(o,path,frames,data,index=0):
 o.animation_data_create()
 if not o.animation_data.action:o.animation_data.action=D.actions.new(o.name+' · 动作')
 fc=o.animation_data.action.fcurves.new(path,index=index)
 fc.keyframe_points.add(len(frames));fc.keyframe_points.foreach_set('co',np.column_stack([frames,data]).astype('f').ravel())
 for a in fc.keyframe_points:a.interpolation='LINEAR'
 fc.update()
def motion(o,path,fr,values):
 for i,v in enumerate(A(values).T):key(o,path,fr,v,i)
def shape(o,name,delta,ts,amt):
 if o.data.shape_keys is None:o.shape_key_add(name='原形')
 b=o.shape_key_add(name=name,from_mix=False);b.slider_min=-5;b.slider_max=5
 a=np.empty(delta.size,'f');o.data.vertices.foreach_get('co',a);a+=delta.ravel()
 b.data.foreach_set('co',a)
 key(o.data.shape_keys,'key_blocks["'+name+'"].value',ts*24+1,amt)
groups=json.load(open('scene.json'))
stream=gzip.open('gorge.gz','rb')
fr=np.arange(0,1441,2);t=fr/24;fr=fr+1
def sample(t,kind,center):
 x,y,z=center.T
 if kind==2:
  a=x*13.4+z*3;b=y*2
  age=np.mod(t*(.79+.13*np.cos(b))+z,9)
  an=5*age+a;an2=2*age+b
  return [x+1.57*(age-4.5)+np.sin(an2)*.56,y+np.cos(an2)*.44,54-age*1.17+.38*np.sin(an2)],[-an,an2]
 h=1-np.clip((t-49)/4.6,0,1);ang=[-16*h,10*h];h=h*h*(1.87-.87*h)
 return [x-h*(3.42+.78*np.sin(10*h)),y+h*(1.72+.53*np.sin(14*h))-.91*np.maximum(0,1-((h-.425)/.205)**2)**2,z+h*(2.91+.19*np.sin(13*h))+np.clip((49-t)/.1,0,1)*4],ang
for j,(name,nv,nf) in enumerate(groups):
 v=np.frombuffer(stream.read(56*nv),'f').reshape(-1,14)
 tri=np.frombuffer(stream.read(nf*12),'I').reshape(-1,3)
 typ=int(v[0,9]);p=v[:,:3];col=v[:,6:9];root=v[0,11:];w=v[:,10];zero=t*0
 if typ in (2,8):
  for i in range(nv//7 if typ==2 else 1):
   if typ==2:
    h=v[7*i,11:];o=obj('落叶 %03d'%i,p[7*i:7*i+7]-h,tri[6*i:6*i+6]-7*i,col[7*i:7*i+7],'05 萧萧')
    tt=np.arange(0,1441,5)/24
   else:h=root;o=obj(name,p,tri,col,'04 新停');tt=np.arange(1170,1291)/24
   loc,ang=sample(tt,typ,h);fs=tt*24+1
   motion(o,'location',fs,A(loc).T)
   for k,val in enumerate(ang):key(o,'rotation_euler',fs,val,k+1)
  continue
 g=('01 夔峡' if j<14 else '02 高台' if j<20 else '03 杜甫') if typ<6 else ('06 帆影' if typ==6 else '07 飞回')
 if name.startswith('新停'):g='04 新停'
 o=obj(name,p-root if typ==6 else p,tri,col,g,not ('岩骨' in name))
 if typ==6:
  x,y,z=root
  motion(o,'location',fr,A([x+3*np.sin(t*.083+y),y+t*1.32-28,.062*np.sin(2*t)]).T)
  key(o,'rotation_euler',fr,-.02*np.sin(1.6*t),1)
 if typ==7:
  a=w[0]+t*(.427+.114*cos(w[0]*13));radius=17+6*sin(w[0]*15)
  loc=A([radius*np.cos(a),radius*np.sin(a),2.4*np.cos(2*a)+.5*np.sin(3*t+w[0])]).T+root
  motion(o,'location',fr,loc);key(o,'rotation_euler',fr,a,2);key(o,'rotation_euler',fr,.26+.22*np.cos(t*2+w[0]),1)
  b=np.clip((np.sin(t*1.72+w[0])+.1)/.63,0,1);amp=(.63*np.sin(t*14+w[0]*16)+.16)*b*b*(3-2*b)
  delta=np.zeros_like(p);delta[:,2]=abs(p[:,0])
  shape(o,'振翅',delta,t,amp);delta[:,2]=0;delta[:,0]=p[:,0];shape(o,'收翼',delta,t,np.cos(amp)-1)
 if typ in (1,3,4,5):
  def osc(label,phase,amount,hz,axis):
   shape(o,label+'甲',np.outer(np.cos(phase)*amount,axis),t,np.sin(t*hz))
   shape(o,label+'乙',np.outer(np.sin(phase)*amount,axis),t,np.cos(t*hz))
  if typ==1:osc('枫叶',v[:,11]+v[:,13]*.7,.55,4.7,[.059,.01,.039])
  if typ==3:
   osc('江风',-1.6*p[:,0]+p[:,1],w*.09,4,[1,0,0]);osc('余波',-p[:,1],w*.062,6.23,[1,0,0]);shape(o,'倾斜',np.outer(w*.114,[1,0,0]),t,zero+1)
  if typ==4:
   osc('袍',-6*p[:,2]+8*p[:,1],w*.06,4,[1,0,0]);osc('摆',p[:,0]*7,w*.042,5,[0,1,0]);shape(o,'衣风',np.outer(w*.043,[1,0,0]),t,zero+1)
  if typ==5:
   osc('飘',-14*w,w*.22,6.6,[0,0,1]);osc('拂',-11*w,w*.13,7,[0,1,0]);shape(o,'扬',np.outer(w*.25,[0,0,1]),t,zero+1)
water=obj('不尽长江',A([[-4300,-4700,0],[4300,-4700,0],[4300,4700,0],[-4300,4700,0]]),A([[0,1,2],[0,2,3]]),np.ones((4,3)),'01 夔峡')
wm,nn,ln=mat('流波');bs=nn['Principled BSDF'];bs.inputs['Base Color'].default_value=(.044,.156,.18,1);bs.inputs['Roughness'].default_value=.19;bs.inputs['Metallic'].default_value=.47
tex=nn.new('ShaderNodeTexNoise');tex.location=(-670,0);tex.noise_dimensions='4D';tex.inputs['Scale'].default_value=1.5
tc=nn.new('ShaderNodeTexCoord');tc.location=(-990,0);ln(tc.outputs['Object'],tex.inputs[0]);bump=nn.new('ShaderNodeBump');bump.location=(-324,0);ln(tex.outputs['Fac'],bump.inputs['Height']);ln(bump.outputs[0],bs.inputs['Normal']);bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.12
for frame in [1,1440]:tex.inputs['W'].default_value=frame*.013;tex.inputs['W'].keyframe_insert(data_path='default_value',frame=frame)
water.data.materials[0]=wm
shots=json.load(open('shots.json'))
def camera(name):
 c=D.cameras.new(name);c.clip_start=.06;c.clip_end=6500;c.sensor_fit='HORIZONTAL';return put(D.objects.new(name,c),'08 镜头')
def orient(a):
 return (Vector(a[3:6])-Vector(a[:3])).to_track_quat('-Z','Y').to_euler()
for i,(sec,a,b) in enumerate(shots):
 o=camera('%02d '%(i+1)+['风急','沙白','落木','长江','万里','独登台','霜鬓','新停','归远'][i])
 start=sec*24+1;end=(shots[i+1][0] if i+1<9 else 60)*24+1
 fr=np.arange(start,end+1);u=(fr-start)/(end-start);u=.47*u+.53*(3-2*u)*u*u
 cams=A(a)+(A(b)-A(a))*u[:,None];motion(o,'location',fr,cams[:,:3]);motion(o,'rotation_euler',fr,[orient(m) for m in cams])
 key(o.data,'lens',fr,18/np.tan(np.radians(cams[:,6]/2)))
 S.timeline_markers.new(o.name,frame=start).camera=o
 if i==0:S.camera=o
for name,a in [('高台',[1.66,-6.4,49.41,2.35,0,49.25,66]),('杯中',[1.32,-1.05,48.665,1.23,-.67,48.312,34]),('江上',[71,14,3.5,65,85,6,62])]:
 o=camera(name);o.location=a[:3];o.rotation_euler=orient(a);o.data.lens=18/tan(radians(a[6]/2))
snd=D.sounds.load(os.path.abspath('../sound.wav'));snd.name='峡声 · 60s';snd.pack();snd.filepath='//sound.wav'
S.sequence_editor_create()
strip=S.sequence_editor.sequences.new_sound('江声',os.path.abspath('../sound.wav'),1,1)
strip.sound=snd
for other in list(D.sounds):
 if other!=snd and other.users==0:D.sounds.remove(other)
S.render.use_sequencer=True
S.frame_set(1370)
for area in B.context.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.overlay.show_overlays=False;a.shading.color_type='VERTEX';a.clip_end=6600;a.clip_start=.06;a.region_3d.view_camera_zoom=8
txt=D.texts.new('读我 · 登高')
txt.write('杜甫《登高》  |  24 fps  ·  1—1440 帧\n打开时为末镜。回到第 1 帧，空格播放。第 1288 帧左右看“只这一叶”。\n切换相机前先解除时间线上的镜头绑定。F12 使用 Cycles，电影和网页共用独立着色器。\n工程中的雾、江面、光线及草叶动画为可编辑近似。原始生成器与独立渲染器见 github.com/wanglu2016/denggao。')
B.ops.wm.save_as_mainfile(filepath=os.path.abspath('../Denggao.blend'),compress=True)

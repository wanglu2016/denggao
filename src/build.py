"""Denggao. World in metres, +Z up. Run from repository root."""
import numpy as np, math, random, gzip, struct,json,sys
from math import sin,cos,sqrt,pi,exp,atan2
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
r=random.Random(767); U=r.uniform; R=r.random; pick=r.choice
rng=np.random.default_rng(767)
A=np.array; V=lambda *xyz:np.array(xyz,float)
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
def C(h):return A(list(bytes.fromhex(h)),float)/255 if isinstance(h,str) else A(h)
def var(c,l=.8,h=1.2):return C(c)*U(l,h)
# indexed surfaces, one animation code per vertex and one axis anchor
groups=[]; meshes=[]; name=''; mode=0; anchor=[0,0,0]; weight=0
def flush(s='',kind=0,origin=(0,0,0)):
 global meshes,name,mode,anchor,weight
 if meshes:
  v=np.concatenate([a for a,b in meshes]); f=np.concatenate([b+i for (a,b),i in zip(meshes,np.cumsum([0]+[len(a) for a,b in meshes]))]).astype('u4')
  groups.append((name,v.astype('f'),f));meshes=[]
 name=s;mode=kind;anchor=origin;weight=0
def mesh(v,f,c,n=None,w=None,org=None):
 v=np.asarray(v,float).reshape(-1,3);f=np.asarray(f).reshape(-1,3)
 if n is None:
  s=v[f];fn=np.cross(s[:,1]-s[:,0],s[:,2]-s[:,0]);n=np.zeros_like(v)
  for i in range(3):np.add.at(n,f[:,i],fn)
  n=unit(n)
 a=np.empty((len(v),14));a[:,:3]=v;a[:,3:6]=n;a[:,6:9]=C(c);a[:,9]=mode;a[:,10]=weight if w is None else w;a[:,11:]=anchor if org is None else org
 meshes.append((a,f))
def grid(m,n,wrap=False):
 a=(np.arange(m-1)[:,None]*n+np.arange(n-int(not wrap))[None,:]).ravel();b=a+1 if not wrap else a//n*n+(a+1)%n
 return np.array([a,b,a+n,b,b+n,a+n]).T.reshape(-1,3)
def pole(points,rads,col,res=7,rough=0,ww=None):
 p=A(points,float);d=unit(np.gradient(p,axis=0));e=np.eye(3)[np.argmin(abs(d[0]))];x=unit(np.cross(d,e));y=np.cross(d,x);t=np.arange(res)*2*pi/res
 ns=x[:,None]*np.cos(t[:,None])+y[:,None]*np.sin(t[:,None])
 v=p[:,None]+ns*(np.broadcast_to(rads,(len(p),))[:,None,None]*(1+rng.uniform(-rough,rough,(len(p),res,1))))
 mesh(v,grid(len(p),res,True),col,ns.reshape(-1,3),None if ww is None else np.repeat(ww,res))
def rod(a,b,w,c,k=.85,n=6):pole([a,b],[w,w*k],c,n)
def lathe(rows,c,n=24,flute=0,ww=None):
 t=np.arange(n)*2*pi/n;co=np.cos(t);si=np.sin(t);v=[]
 for j,(x,y,z,w,d) in enumerate(rows):
  a=1+flute*(np.sin(9*t+j*.21)+.5*np.sin(15*t-j*.28))
  v.append(np.stack((x+w*co*a,y+d*si*a,z+co*0),-1))
 mesh(v,grid(len(v),n,True),c,w=None if ww is None else np.repeat(ww,n))
def oval(o,rad,c,n=12,m=8):
 x,y,z=o;a,b,d=rad
 lathe([(x,y,z+d*sin(t),a*cos(t),b*cos(t)) for t in np.linspace(-pi/2,pi/2,m)],c,n)
def stone(o,rad,col,res=8):
 a,b,h=rad;z=U(0,6);t=np.arange(res)*2*pi/res+z+rng.uniform(-.2,.2,res)
 base=np.stack([np.cos(t)*a,np.sin(t)*b,0*t],-1)*rng.uniform(.8,1.18,(res,1))
 v=[];cs=[];tilt=U(-.18,.18) if h<5 else U(-.046,.046)
 for sc,dz in [(0,-1),(.85,-.86),(1,.35),(.8,.82),(.41,.97),(0,1)]:
  p=base*sc*rng.uniform(.9,1.1,(res,1));p[:,2]=h*(dz+tilt*(p[:,0]/a)+sc*rng.uniform(-.084,.084,res));p[:,0]+=dz*.19*a
  v.append(p+o);cs.extend([C(col)*(.82+.24*dz)]*res)
 f=grid(6,res,True);p=A(v).reshape(-1,3)[f];n=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
 mesh(p,np.arange(p.size//3),A(cs)[f].reshape(-1,3),n.repeat(3,0))
# tileable multi-scale noise, reused by the film and the web
N=512
def noise(s):
 g=gaussian_filter(rng.standard_normal((N,N)),s,mode='wrap');return g/g.std()
def tex(x):return np.uint8(np.clip(128+x*43,0,255))
noisemap=np.stack([tex(sum(noise(24/2**i)*.61**i for i in range(6))),tex(noise(4)),tex(noise(1.2)),tex(noise(.12))],2)
open('grain.bin','wb').write(noisemap.tobytes())
def field(x,y,k=1,seed=0):
 return map_coordinates(noisemap[:,:,1].astype(float)/43-2.96,[x*4/k+seed,y*4/k+seed*7],order=1,mode='grid-wrap')
def river(y):return 104+57*np.sin(y*.009)+53*np.sin(y*.0037)-y*.045
def rim(y,side):return river(y)+side*(111+22*np.sin(.019*y+side)+26*np.cos(y*.007)+36*np.cos(.002*y))
# Side slopes with folded beds, exposed buttresses and a series of overlapping ridges
forest=[]
for side in [-1,1]:
 for j,(offset,height,div) in enumerate([(0,240,304),(270,355,185),(635,480,121),(1220,740,86)]):
  flush(('西' if side<0 else '东')+'岸 · '+['危崖','石脊','群山','云岭'][j])
  m=int(div*.30);n=div*2
  t=np.linspace(-1,1,n);y=np.sign(t)*abs(t)**1.62*3450+235
  u,y=np.meshgrid(np.linspace(0,1,m)**1.4,y,indexing='ij')
  v=y+field(u*116,y,97,j)*19+field(u*300,y,18,38)*2.3
  foot=rim(v,side)-97*np.exp(-((v-218)/132)**2)*(side==-1)+side*(offset+field(v,u*243,130,j+21)*32+field(v,u*76,26,4)*6+field(v,u*110,7,55)*4.6)
  x=foot+side*(u*(510+offset*.35)+field(y,u*480,58,13)*16*np.sin(u*3))
  ridge=.78+.28*np.sin(v*.012+j*2+side*2)+.18*np.cos(v*.027+side)+.16*field(v,x*.54,109,30)+.14*field(v,x*.28,49,18)
  if j==0:
   ridge*=1-.71*np.exp(-((v-105)/173)**2)*(side==-1)
  ridge=np.maximum(.14,ridge)
  b=field(v+u*94,u*318,18,94);a=field(v-u*69,u*320,4,43)
  z=(height*ridge+22*b+10*a+field(v,x,3)*2)*np.minimum(1,(u*2.42)**.61)*np.maximum(.0,1-(np.maximum(0,u-.53)/.47)**1.6)-9
  z+=np.minimum(1,u*10)*(np.sin(z*.32+v*.073)*1.45+np.sin(z*.82+v*.15)*.45)
  p=np.stack([x,v,z],2)
  normal=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0))*-side)
  sl=normal[:,:,2];g=field(v,x,15,55);broad=field(v,x,63)
  mask=np.clip((sl-.42)*1.8+g*.25,0,1)[:,:,None]
  col=C('42505a')+np.clip(.55+.25*b+.12*g+.08*a,0,1)[:,:,None]*C('555041')
  trees=C('223d40')+np.clip(.3+.28*broad+.13*a,0,1)[:,:,None]*C('965026')
  col=col*(1-mask)+trees*mask
  col*=np.clip(.93+.13*g+.11*a+.1*b,.42,1.37)[:,:,None]
  f=grid(m,n)
  mesh(p,f if side<0 else f[:,::-1],col.reshape(-1,3),normal.reshape(-1,3))
  if j==0:
   inds=np.where((z>2)&(sl>.17)&(abs(v)<1170)&(u<.65))
   for i in rng.choice(len(inds[0]),min(len(inds[0]),4100),replace=False):
    k=inds[0][i],inds[1][i]
    forest.append((p[k],trees[k],U(1.1,4.35)))
flush('满山秋色')
def copse(items):
 o,c,s=map(A,zip(*items));n=len(o)
 # branching tapered trees, clusters rooted in the rock
 v=[];cs=[];f=[]
 for i in range(3):
  a=i*2.094+rng.uniform(-.36,.36,n)
  axis=np.stack((np.cos(a),np.sin(a),a*0),1)
  base=o+axis*s[:,None]*.32
  z=rng.uniform(.66,1.35,n)[:,None]*s[:,None]
  start=len(v)
  for h,width in [(-.6,.025),(.09,.46),(.26,.14),(.33,.35),(.56,.095),(.62,.245),(1.18,.004)]:
   for j in [-1,1]:
    v.append(base+axis*(s[:,None]*j*width)+z*[.06,0,h])
    cs.append(c*(.81+h*.36))
  f.extend(grid(7,2)+start)
 nvert=len(v)
 mesh(np.stack(v,1),A(f)[None]+np.arange(n)[:,None,None]*nvert,np.stack(cs,1).reshape(-1,3),n=np.tile([.22,-.48,.85],(n*nvert,1)))
copse(forest)
# closing range
for j in range(4):
 flush('峡尽处 · '+str(j))
 x,y=np.meshgrid(np.linspace(-3200,3200,320),np.linspace(1600+450*j,2260+450*j,40))
 z=(180+j*130+field(x,y,150,7)*75+field(x,y,50)*25+field(x,y,10)*9)*np.sin(np.linspace(0,pi,40))[:,None]-15
 mesh(np.stack([x,y,z],2),grid(*z.shape),'405068')
flush('沙洲 · 白石')
def island(x,y,a,b,h):
 ang=np.linspace(0,2*pi,100,endpoint=False);v=[]
 for d in np.linspace(.01,1.1,14):
  t=np.sin(ang)*b*d;s=np.cos(ang)*a*d
  v.append(np.stack((x+s+.21*t+.005*t*t,y+t,h*(1-d**2)+rng.uniform(-.044,.044,len(t))*d),1))
 mesh(v,grid(14,len(t),True)[:,::-1],'ecd4aa',n=np.tile([0,0,1],(1400,1)))
 for i in range(86):
  t=U(-b,b);s=U(-a,a);k=U(.25,1.5)
  stone([x+s+.21*t+.005*t*t,y+t,max(0,h*(1-(s/a)**2-(t/b)**2))],[k,k*.73,k*U(.39,.87)],var('857867'))
island(108,122,14,55,2.35);island(194,258,11,40,1.4)
flush('孤台 · 岩骨')
stone([-9,-9,19],[16,14,29],'605851',18)
for i in range(54):
 t=U(0,2*pi);z=U(25,41);w=U(2.3,5.8)
 stone([-8+11*cos(t),-9+10*sin(t),z/2-2],[w,w*1.2,z*.52],var('63564d'),10)
for i in range(85):
 x=U(-13,4);y=U(-12,1.2)
 stone([x,y,45.2],[U(1.2,3),U(1.8,3),U(1.85,2.69)],var('81715f'))
stone([-.6,-1.4,46.27],[4.3,3.65,1.65],'837968',14)
# level cap slab
def slab(x,y,z,a,b,h,c):
 t=np.linspace(0,2*pi,14,endpoint=False);base=np.stack((a*np.cos(t),b*np.sin(t),t*0),1)*rng.uniform(.8,1.15,(len(t),1))
 p=[base*s+[x,y,z+d*h] for s,d in [(0,-1),(1,-.93),(1,-.12),(.93,0),(0,0)]]
 mesh(p,grid(5,len(t),True),c)
slab(-.6,-.7,48,3.05,2.42,1.4,'998773')
for i in range(255):
 x=U(-4,3);y=U(-5,1)
 if x*x+y*y<.6:continue
 s=U(.025,.26);stone([x,y,47.94 if ((x+.6)/3)**2+((y+.7)/2.4)**2<.88 else 47.65],[s,s*U(.5,1.3),s*.59],var('746051'))
# maple: lateral crown swept out over the precipice
# vertical escarpment below the terrace
for j in range(65):
 x=U(-38,5);y=U(-36,1.6);z=U(32,40)
 stone([x,y,z*.47],[U(2,6),U(2,7),z*.54],var('5a5748'),10)
# scrub in the cliffs
state=r.getstate(); st=rng.bit_generator.state
scrub=[]
for i in range(940):
 a=U(-.1,1.85);z=U(8,43);w=U(.38,1.32)
 x=-8+cos(a)*(13.5+z*.028);y=-9+sin(a)*14.1
 if R()<.19: stone([x,y,z],[w*2.8,w*2.4,w*1.77],var('53473b'))
 scrub.append(([x,y,z],var(pick(['8f401c','303a25','a76123','58271f'])),w))
copse(scrub)
r.setstate(state);rng.bit_generator.state=st
flush('霜枫 · 老干')
leaves=[];tips=[]
def branch(o,d,w,depth):
 p=A(o);v=A(d);q=p+.45*v+unit(rng.normal(size=3))*.085*np.linalg.norm(v);t=p+v
 pole([p,q,t],[w,w*.78,w*.54],var('422c27'),max(4,depth+3),.18)
 if depth:
  for i in range(2+(R()<.28)):
   a=U(0,6.28);e=unit(unit(v)*.66+V(cos(a),sin(a),U(-.53,.67))*.89+[.19,0,.08])
   branch(t if i==0 else q+(t-q)*U(.2,1),e*np.linalg.norm(v)*U(.47,.85),w*U(.45,.69),depth-1)
 else:
  tips.append(t)
  if R()<.75:
   k=pick(['d14415','b53316','e77016','ef8c23','902c17','9f2211'])
   for i in range(r.randint(9,25)):
    leaves.append((t+rng.normal(0,[.135,.123,.073]),U(.033,.10),var(k)))
pole([[-4,-1,46],[-3.64,-.85,48],[-3.98,-.67,49.1],[-3.47,-.36,50.31],[-2.64,.1,51.07],[-2.01,.45,51.6]],[.74,.51,.45,.32,.225,.07],'342529',16,.21)
for o,d,w,dep in [((-3.5,-.4,50.29),(2.03,.41,.42),.219,6),((-3.91,-.61,49.2),(1.18,1.39,.82),.17,5),((-3.5,-.43,50.25),(-.37,-.65,1.8),.25,5),((-3.9,-.59,49.2),(-1.55,1.29,1.2),.175,5),((-3.8,-.68,49.02),(.38,-1.41,1.86),.162,5)]:
 branch(o,d,w,dep)
for i in range(18):
 a=U(0,6.28);d=V(cos(a),sin(a),0);o=V(-3.7,-.8,48.5)
 pole([o+d*.28,o+d*.61-[0,0,.62],o+d*1.2-[0,0,.79],o+d*2-[0,0,1.1]],[.13,.17,.098,.01],var('473032'))
def leafbatch(leaves,flat=False):
 # forked outlines
 if not leaves:return
 o,s,c=map(A,zip(*leaves));n=len(o)
 axis=unit(rng.uniform(-1,1,(n,3))*[1,1,.02 if flat else .74])
 b=unit(np.cross(axis,rng.normal(size=(n,3)) if not flat else [0,0,1]))
 h=np.cross(axis,b)
 template=A([[0,-.75,0],[-.73,.41,.05],[-.32,.29,0],[.08,1.2,.18],[.38,.28,0],[.79,.41,.15],[0,0,.19]])
 v=o[:,None]+(template[None]@np.stack([b,axis,h],1))*s[:,None,None]
 f=A([[6,i,(i+1)%6] for i in range(6)])[None]+np.arange(n)[:,None,None]*7
 mesh(v,f,np.repeat(c,7,0),n=np.repeat(abs(h[:,2:])*[0,0,1]+h*[.6,.6,0],7,0),w=np.repeat(s,7),org=np.repeat(o,7,0))
flush('丹叶',1);leafbatch(leaves[::2])
flush('积叶')
leafbatch([(V(U(-2.46,1.42),U(-2.2,.62),U(48.002,48.014)),U(.019,.068),var(pick(['a54e1c','d07928','8b3920','583522']))) for i in range(480)],True)
flush('风中落木',2)
leafbatch([(V(U(-8,9),U(-2.5,14),U(46,55)),U(.026,.081),var(pick(['df5921','ef9026','af2f10','f8b143']))) for i in range(310)])
# silver grass
flush('荻花',3)
vs=[];fs=[];cs=[];ws=[]
for j in range(82):
 x,y=U(-4,4),U(-5,1.6)
 if abs(x)<1.92 or (y<-.6 and x>0 and x<2.84):continue
 o=V(x,y,47.56);ht=U(.41,1.04)
 for i in range(49):
  p=o+V(U(-.28,.28),U(-.28,.28),U(-.14,.12));d=V(U(-.38,.51),U(-.36,.42),U(.32,1))*ht
  plume=i<5
  if plume:d=d*[.45,.45,.25]+V(.12,0,ht)
  b=unit(np.cross(d,[0,0,1]))*U(.006,.022);k=len(vs);cc=var(pick(['d8913c','a96d2f','eebe60','87632d']))
  for h in [0,.4,.73,1]:
   q=p+d*h+V(.27,0,-.11 if plume else -.39)*h*h*ht
   vs.extend([q-b*(1-h),q+b*(1-h)]);cs.extend([cc*(h*.64+.5)]*2);ws.extend([h*h*ht]*2)
  fs.extend(grid(4,2)+k)
  if plume:
   for _ in range(15):
    a=q+V(.17,.01,.15)*R();e=V(U(.032,.13),U(-.03,.03),U(.016,.087))
    k=len(vs);vs.extend([a,a+e*.44+[0,.005,.014],a+e]);cs.extend([var('ffdda0')]*3);ws.extend([ht]*3);fs.append([k,k+1,k+2])
mesh(vs,fs,cs,w=ws)
# solitary poet. Expressive back, long double gown, wind-blown lappet, topknot
flush('子美 · 布履')
for x,y in [(-.133,.072),(.115,-.057)]:
 oval([x,y,48.061],[.078,.177,.061],'211f20')
 oval([x,y+.139,48.097],[.065,.052,.048],'31292b')
 rod([x,y,48.04],[x*.87,.02,48.5],.061,'2c282b')
flush('子美 · 秋衣',4)
def robe(rows,col,w,n=80,k=.052):lathe([(x,y,48+z,a,b) for z,x,y,a,b in rows],col,n,k,w)
robe([(.129,.09,0,.30,.23),(.25,.05,0,.226,.165),(.76,0,0,.145,.114),(.935,0,0,.13,.1)],'958472',[1,.74,.13,0])
robe([(.186,.105,-.021,.337,.256),(.211,.101,-.024,.333,.25),(.36,.039,-.02,.273,.213),(.61,.012,-.01,.216,.184),(.81,0,0,.189,.15),(.96,0,.012,.162,.128),(1.04,0,.021,.177,.124),(1.19,-.009,.029,.205,.147),(1.291,0,.057,.227,.145),(1.36,0,.087,.184,.132),(1.4,0,.103,.08,.08)],'334049',[1,.98,.55,.3,.1,0,0,0,0,0,0])
flush('子美 · 腰带')
robe([(.94,0,.008,.181,.15),(.975,0,.012,.186,.157),(1.002,0,.015,.185,.155)],'512e25',[0]*3,56,.016)
for h in [.949,.992]:robe([(h,0,.012,.19,.161),(h+.006,0,.012,.19,.161)],'b48452',[0,0],56,0)
for sign in [-1,1]:
 x=sign*.202;y=.284 if sign==1 else .196
 pole([[x*.52,.076,49.28],[x,.055,49.205],[x*1.21,.07,48.989],[x*1.23,.129,48.874],[x*1.26,y,49.055],[x*1.25,y+.067,49.16]],[.125,.133,.119,.112,.106,.078],'364049',24,.075)
 robe([(.694,x*1.25,.146,.014,.049),(.728,x*1.25,.14,.082,.132),(.85,x*1.25,.149,.111,.151),(1.043,x*1.16,.136,.127,.172),(1.224,x,.064,.119,.134),(1.295,x*.87,.058,.1,.083),(1.305,x*.63,.083,.077,.061)],'35424a',[0]*7,38,.052)
 if sign==1:
  pole([[.25,.32,49.12],[.276,.362,49.16],[.303,.437,49.207]],[.07,.056,.044],'b1a08c',17)
  oval([.306,.438,49.205],[.048,.056,.052],'ae7153')
  for i in range(4):
   z=49.183+i*.014;pole([[.319,.416,z],[.35,.45,z+.008],[.342,.473,z+.004],[.313,.483,z]],[.01,.01,.009,.006],'c28a6b')
  pole([[.293,.429,49.217],[.292,.468,49.234],[.328,.472,49.23]],[.016,.014,.009],'be876a')
flush('竹杖')
pole([[.454,.49,48],[.398,.474,48.56],[.324,.454,49.18],[.315,.456,49.29],[.306,.425,49.33],[.301,.364,49.326]],[.018,.016,.017,.024,.023,.012],'733918',12,.1)
for i in range(6):oval([.453-i*.02,.49-i*.006,48.02+i*.18],[.019,.02,.013],'92623e')
flush('子美 · 霜鬓')
robe([(1.313,0,.08,.124,.124),(1.354,0,.092,.116,.119),(1.425,0,.128,.076,.078)],'c1b59f',[0]*3,32,.018)
oval([.004,.134,49.431],[.073,.069,.108],'97573d',24)
oval([.017,.169,49.53],[.099,.108,.133],'bd8258',32,20)
oval([.025,.21,49.485],[.08,.078,.088],'b97a50',24)
pole([[.041,.258,49.56],[.049,.302,49.508],[.05,.281,49.50]],[.009,.018,.018],'c7885d',12)
for s in [-1,1]:
 oval([s*.096+.013,.156,49.514],[.014,.025,.035],'b17651')
 rod([s*.025+.033,.278,49.549],[s*.067+.028,.256-s*.008,49.56],.008,'56443c',.46)
 rod([s*.02+.033,.279,49.533],[s*.055+.03,.264-s*.007,49.535],.003,'332925')
oval([.009,.126,49.569],[.108,.118,.122],'505052',32,18)
oval([0,.079,49.69],[.06,.065,.064],'363439',24)
for i in range(124):
 a=U(.26,2.89);v=V(cos(a),-sin(a),0)
 q=V(.009,.126,49.566)
 pole([q+v*.087+[0,0,U(-.078,-.053)],q+v*.119+[0,0,.012],q+v*.103+[0,0,.064],q+v*.054+[0,-.02,.112],q+[0,-.043,.138]],[.002,.004,.004,.003,.001],var(pick(['b1a999','857c74','96918a','5a4b47'])),4)
for i in range(60):
 a=U(0,pi);v=V(.079*cos(a),.076*sin(a),0);p=V(.027,.209,49.473)+v
 pole([p,p+V(0,.009,-.052),V(.06,.296,49.36)+v*.63,V(U(.077,.135),.318,49.292+U(-.031,.041))+v*.33],[.004,.007,.006,.0006],var(pick(['967f68','393536','bbb1a1'])),4)
robe([(1.66,0,.09,.066,.069),(1.68,0,.09,.067,.069)],'31232a',[0,0],28,0)
flush('飘带',5)
for center,width,length,color in [([0,.082,49.67],.011,.34,'2b2529'),([0,.078,49.665],.009,.272,'312731'),([.15,-.044,48.984],.028,.61,'783d2c'),([.147,-.043,48.975],.024,.49,'9b4934')]:
 pts=[];ws=[]
 for a in np.linspace(0,1,30):
  p=A(center)+V(length*a,-.156*sin(a*2.6),-.54*a*length+sin(7*a)*width)
  pts.extend([p+[0,-.005,width],p+[0,.005,-width]]);ws.extend([a*length]*2)
 mesh(pts,grid(30,2),color,w=ws)
# abandoned celadon cup
flush('新停 · 盏')
slab(1.23,-.67,48.245,.415,.37,.31,'655651')
def pot(profile,col):
 lathe([(1.23,-.67,48.246+h,a,a) for a,h in profile],col,64)
pot([(0,0),(.032,0),(.032,.012),(.027,.015),(.045,.025),(.063,.049),(.07,.078),(.066,.078),(.059,.05),(.041,.03),(.024,.022),(0,.02)],'a7bfa8')
pot([(.07,.075),(.071,.078),(.069,.08),(.065,.078)],'e6c687')
for j,(x,y,sc) in enumerate([(62,64,1),(111,290,1.18),(23,436,.76),(77,-76,1)]):
 flush('江舟 '+str(j+1),6,[x,y,0])
 def pt(a,b,z):return V(x+a*sc,y+b*sc,z*sc)
 for k in range(6):
  vs=[]
  for a in np.linspace(-1,1,34):
   q=1-a**4*.97
   for l in [k,k+1]:
    vs.extend([pt(s*q*(1+l*.125),a*7.5,-.29+l*.214+.88*a**4) for s in [-1,1]])
  for s in [0,1]:mesh(vs,grid(34,2)*2+s,var('522d21'))
  if k==5:mesh(vs,grid(34,4).reshape(33,6,3)[:,2:4], '865330')
 rod(pt(0,.85,.7),pt(0,.85,13),.1,'3e2520')
 for k in range(11):
  vs=[]
  for a in np.linspace(-1,1,17):
   for b in [k,k+1]:vs.append(pt(a*(3.16-b*.063),.92+.96*(1-a*a)+a*1.04+b*.08,2.84+b*.82+a*.35))
  mesh(vs,grid(17,2),var('d5a362' if j!=1 else 'af532e',.89,1.07))
  pole(vs[::2],.038,'6b4022',4)
 for s in [-1,1]:
  rod(pt(0,.85,12.61),pt(0,6*s,1.3),.021,'3e2825')
  rod(pt(0,.85,12.8),pt(s*1.6,0,1),.016,'513121')
 for k in range(6):
  v=[]
  for t in np.linspace(0,pi,12):
   for b in [k,k+1]:v.append(pt(1.41*cos(t),-5.1+b*.61,.76+1.43*sin(t)))
  mesh(v,grid(12,2),var('83563b'))
for i in range(29):
 cx,cy,cz=((100,122,12) if i<12 else ((18,31,50) if i<21 else (117,184,86)))
 a=U(-pi,pi);rad=U(7,23);speed=U(.28,.53)
 flush('飞回 %02d'%i,7,[cx+U(-9,9),cy+U(-10,10),cz+U(-4,5)])
 weight=a
 col='e6dfc9' if i<12 else '302f30'
 oval([0,0,0],[.073*rad/16,.26,.072],col)
 pole([[0,.12,.023],[0,.265,.069],[0,.36,.051]],[.057,.044,.002],'403737')
 for s in [-1,1]:
  p=[]
  for x,y,b,z in [(0,0,.14,0),(.21,.04,.16,.102),(.41,.042,.123,.13),(.56,-.021,.089,.106),(.75,-.22,.005,.037)]:
   p.extend([[s*x,y-b,z],[s*x,y+.04,z+.023],[s*x,y+b,z]])
  mesh(p,grid(5,3),col)
  for k in range(6):
   x=.43+.033*k
   mesh([[x*s,.008,.126],[(x+.087)*s,0,.11],[(x+.098)*s,-.19-k*.009,.072]],[[0,1,2]],'383637')
 mesh([[-.053,-.123,0],[.053,-.123,0],[.128,-.346,.067],[-.128,-.346,.067]],[[0,1,2],[0,2,3]],col)
flush('只这一叶',8,[1.23,-.67,48.274])
# one red maple key leaf drops into the empty cup
outline=[(0,-.65),(-.7,-.39),(-.47,-.26),(-.98,.12),(-.76,.15),(-.84,.53),(-.31,.35),(-.22,.86),(-.12,.79),(0,1.34),(.17,.72),(.25,.81),(.32,.31),(.88,.51),(.77,.12),(.96,.05),(.45,-.29),(.66,-.42)]
p=[[x*.032,y*.032,.004*(1-x*x)+.004*y*y] for x,y in outline]+[[0,0,0]]
mesh(p,[[18,(i+1)%18,i] for i in range(18)],'ca320d')
for i in [3,5,9,13,15]:
 rod([0,-.016,.001],A(p[i])*.91+[0,0,.001],.00088,'ffac38',.25,4)
rod([0,-.046,.006],[0,-.015,.001],.001,'cf611b')
flush()
info=[];fo=gzip.open('gorge.gz','wb',5)
for name,v,f in groups:
 print(name,len(v),len(f),flush=True);info.append([name,len(v),len(f)])
 fo.write(v.tobytes());fo.write(f.tobytes())
fo.close()
json.dump(info,open('scene.json','w'),ensure_ascii=False)

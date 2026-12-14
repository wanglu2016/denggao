'use strict'
const $=id=>document.getElementById(id),canvas=$('view'),video=$('movie'),audio=$('sound')
const poem='风急天高猿啸哀 渚清沙白鸟飞回 无边落木萧萧下 不尽长江滚滚来 万里悲秋常作客 百年多病独登台 艰难苦恨繁霜鬓 潦倒新停浊酒杯'.split(' ')
const shots=[[0,[0.42,-4.53,49.32,0.82,0.2,50.45,68],[1.35,-5.4,49.36,2.42,0.2,49.76,65]],[7,[92,73,13,99,131,9,62],[115,101,16,109,146,7,69]],[14,[-1.18,-3.7,49.9,-0.58,0,50.8,64],[-0.63,-2,49.89,0.26,2,49.23,68]],[21,[67,-6,2,64,74,9,52],[76,36,4.6,65,85,8,57]],[30,[79,83,150,134,264,6,68],[107,175,132,120,397,41,61]],[37,[35,51,66,-4,-2,45,33],[12,20,51,-1,0,48.5,37]],[44,[1.56,-2,49.59,0.37,0,49.35,50],[0.42,-1.32,49.63,0.295,0,49.45,51]],[50,[1.62,-1.34,48.61,1.206,-0.64,48.36,39],[1.32,-1.05,48.665,1.23,-0.67,48.312,34]],[55,[1.66,-5.81,49.31,2.21,0,49.14,63],[1.79,-8.23,49.72,2.31,0,49.27,65]]]
const shot=t=>shots.filter(a=>t>=a[0]).length-1
function filmCam(t){
 const i=shot(t),[s,a,b]=shots[i]
 let u=(t-s)/((shots[i+1]?.[0]||60)-s);u=.47*u+.53*(3-2*u)*u*u
 return plus(mul(a,1-u),mul(b,u))
}
function leaf(t){
 let h=1-clamp((t-49)/4.6,0,1);h=h*h*(1.87-.87*h)
 return [1.23-h*(3.42+.78*sin(10*h)),-.67+h*(1.72+.53*sin(14*h))-.91*max(0,1-((h-.425)/.205)**2)**2,48.274+h*(2.91+.19*sin(13*h))]
}
const boat=t=>[60.95+3*sin(t*.083+64),64+t*1.32-28+6.56,3.1+.062*sin(2*t)]
const poet=[.065,.347,49.53]
const spots={
 '高台':()=>[1.66,-6.4,49.41,2.35,0,49.25,66],
 '诗人眼前':()=>[...poet,51,171,22,77],
 '船头':t=>[...boat(t),104,260,14,72],
 '相望':t=>[...poet,...boat(t),34],
 '追叶':t=>{const p=leaf(t),h=clamp((53.6-t)/4.6,0,1);return [...plus(p,[.18+.43*h,-.32-.65*h,.345+.03*h]),...p,41]},
 '盏边':()=>[1.37,-1.081,48.71,1.23,-.67,48.308,37],
 '白沙':()=>[109,95,7,103,175,6,71],
 '云端':()=>[86,68,172,149,315,18,70],
 '霜鬓':()=>[1.08,-1.77,49.56,.36,0,49.41,49],
 '电影':filmCam
}
let lift=0
let mode='home',T=57,scene='高台',running=false,lite=location.hash==='#lite',mute=true,rate=1,pace=1.8,draw=null,loading=null,cam=null,free=false,dirty=true,last=0,request=0,keys=new Set(),drag=null
function screenMode(m){
 mode=m;keys.clear();drag=null;$('info').close()
 for(let i of ['home','film','world','load'])$(i).hidden=i!==m
 if(m!=='film')video.pause()
 if(m!=='world')audio.pause()
}
function home(){request++;screenMode('home');history.replaceState(null,'',location.pathname)}
function panel(id){if(mode==='world')pause();for(let s of document.querySelectorAll('article'))s.hidden=s.id!==id;$('info').showModal()}
function film(t,autoplay){
 request++;screenMode('film')
 if(!video.getAttribute('src'))video.src='Denggao.mp4'
 video.currentTime=t>=59.96?0:t
 if(autoplay)video.play().catch(()=>{})
}
function take(){
 video.pause()
 if(video.seeking){video.addEventListener('seeked',()=>{if(mode==='film')take()},{once:true});return}
 enter('电影',Math.floor(video.currentTime*24)/24)
}
function sync(){
 if(mode!=='world'||mute||!running){audio.pause();return}
 audio.playbackRate=rate;audio.currentTime=T;audio.play().catch(()=>{mute=true;labels()})
}
function pause(){running=false;sync();dirty=true}
function labels(){
 $('quality').textContent=lite?'高清':'轻量';$('music').textContent=mute?'开声':'静音'
 $('run').textContent=running?'暂停':'继续';$('time').value=Math.floor(T*24+.0001);$('clock').textContent=T.toFixed(2)+' s'
 $('speed').textContent=rate+'×';$('step').textContent=pace===1.8?'步行':pace===14?'疾行':'飞越'
 $('line').textContent=(poem[shot(T)]||'登高　杜甫')+'  ﹀'
 for(let b of $('spots').children)b.classList.toggle('active',!free&&b.textContent===scene)
 $('halves').hidden=scene!=='相望'||free
}
function choose(s){
 scene=s;free=false;cam=spots[s](T);dirty=true;labels()
}
function follow(){enter('追叶',49,true,.5)}
async function enter(s,t,play=false,speed=1){
 const ticket=++request;screenMode('load')
 $('msg').textContent='正入夔峡…';$('retry').hidden=true;$('retry').onclick=()=>enter(s,t,play,speed)
 try{
  if(!draw)draw=await (loading??=renderer(canvas,n=>$('msg').textContent='正入夔峡　'+n+' / 5'))
  if(ticket!==request)return
  screenMode('world');$('hud').hidden=false;$('unhide').hidden=true
  T=clamp(t,0,1439/24);rate=speed;running=play;choose(s)
  last=performance.now();sync()
 }catch(e){console.error(e);loading=null;$('msg').textContent='漫游未能载入。'+e.message.slice(0,100);$('retry').hidden=false}
}
for(let [i,l] of poem.entries()){
 let b=document.createElement('button');b.innerHTML=l+'<span>00:'+String(shots[i][0]).padStart(2,'0')+' ↗</span>'
 b.onclick=()=>enter('电影',[3,10.7,16,26,33,41.9,47.6,53.7][i]);$('lines').appendChild(b)
}
function select(s){
 if(s==='追叶')return follow()
 rate=1;choose(s);sync()
}
for(let s in spots){let b=document.createElement('button');b.textContent=s;b.onclick=()=>select(s);$('spots').appendChild(b)}
function hideUI(){$('hud').hidden=!$('hud').hidden;$('unhide').hidden=!$('hud').hidden}
$('music').onclick=()=>{mute=!mute;if(!mute)running=true;labels();sync()}
$('quality').onclick=()=>{lite=!lite;dirty=true}
$('reset').onclick=()=>choose(scene)
$('step').onclick=()=>{pace=pace===1.8?14:pace===14?86:1.8;labels()}
$('speed').onclick=()=>{rate=rate===1?.5:rate===.5?.25:1;labels();sync()}
$('run').onclick=()=>{if(T>=1439/24)T=scene==='追叶'?49:0;if(scene==='追叶'&&T>=54.6)T=49;running=!running;dirty=true;sync()}
function seek(f){pause();T=clamp(f,0,1439)/24}
$('time').oninput=e=>seek(+e.target.value)
function move(forward,side,up){
 const v=unit(sub(cam.slice(3,6),cam.slice(0,3))),x=unit(cross(v,[0,0,1]))
 const p=plus(plus(plus(cam.slice(0,3),mul(v,forward)),mul(x,side)),[0,0,up]);p[2]=clamp(p[2],.16,880)
 cam=[...p,...plus(p,v),cam[6]];dirty=free=true
}
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]}
canvas.onpointerup=canvas.onpointercancel=()=>drag=null
canvas.onpointermove=e=>{
 if(!drag||!cam)return
 let p=cam.slice(0,3),[x,y,z]=unit(sub(cam.slice(3,6),p))
 let k=cam[6]*PI/180/canvas.clientWidth
 const a=atan2(x,y)-(e.clientX-drag[0])*k,b=clamp(Math.asin(z)+(e.clientY-drag[1])*k,-1.545,1.545)
 drag=[e.clientX,e.clientY];cam=[...p,...plus(p,[sin(a)*cos(b),cos(a)*cos(b),sin(b)]),cam[6]];dirty=free=true
}
canvas.onwheel=e=>{e.preventDefault();move(-clamp(e.deltaY,-120,120)*pace*.0015,0,0)}
for(let b of document.querySelectorAll('[data-key]')){
 b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);keys.add(b.dataset.key)}
 b.onlostpointercapture=b.onpointercancel=b.onpointerup=()=>keys.delete(b.dataset.key)
}
window.onkeydown=e=>{
 if(mode!=='world'||$('info').open||e.ctrlKey||e.metaKey)return
 let k=e.key.toLowerCase()
 if([' ','arrowright','arrowleft'].includes(k))e.preventDefault()
 if(k===' '&&!e.repeat)$('run').click()
 if(k==='h'&&!e.repeat)hideUI()
 if(k==='arrowright'||k==='arrowleft')seek(Math.round(T*24)+(k==='arrowright'?1:-1))
 if(k==='escape')home()
 if(/^[1-9]$/.test(k))select(Object.keys(spots)[+k-1])
 if(['a','w','s','d','q','e','shift'].includes(k))keys.add(k)
}
window.onkeyup=e=>keys.delete(e.key.toLowerCase())
window.onblur=()=>{keys.clear();drag=null}
document.onvisibilitychange=()=>{if(document.hidden&&mode==='world')pause()}
window.onresize=()=>dirty=true
function tick(now){
 requestAnimationFrame(tick)
 if(mode!=='world'||!draw)return
 let dt=max(0,(now-last)/1000);last=now
 if(running){
  T+=dt*rate
  if(T>=1439/24||scene==='追叶'&&T>=54.6){T=min(T,1439/24);pause()}
  if(!mute&&Math.abs(audio.currentTime-T)>.4)audio.currentTime=T
  dirty=true
 }
 if(!dirty&&!keys.size)return
 if(!free)cam=spots[scene](T)
 if(keys.size){
  const d=pace*min(.09,dt)*(keys.has('shift')?6:1),k=(a,b)=>d*(keys.has(a)-keys.has(b))
  move(k('w','s'),k('d','a'),k('e','q'))
 }
 labels();dirty=false
 draw(cam,T,lite,scene==='相望'&&!free?[...plus(boat(T),[0,0,lift]),0,0,49,8.4]:null)
}
requestAnimationFrame(tick)
const hash=location.hash.slice(1)
if(hash==='film')film(0,false)
else if(hash==='world'||hash==='lite')enter('高台',57)
else if(hash==='leaf')follow()
else if(hash==='pair')enter('相望',22)
else if(hash==='read')panel('poetry')
else if(/^take=\d+(\.\d+)?$/.test(hash))enter('电影',+hash.split('=')[1])
$('lift').oninput=e=>{
 lift=+e.target.value;$('height').textContent='升高 '+lift+' 米';dirty=true
}

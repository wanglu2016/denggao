from render import *
import subprocess
shots=json.load(open('shots.json'))
def cam(t):
 j=sum(t>=s[0] for s in shots)-1
 sec,a,b=shots[j]
 u=(t-sec)/((shots[j+1][0] if j+1<len(shots) else 60)-sec)
 u=.47*u+.53*(3-2*u)*u*u
 return A(a)*(1-u)+A(b)*u
if __name__=='__main__':
 w=1920;h=1080
 init(w,h,4)
 start=time.time()
 for j,(sec,_,_) in enumerate(shots):
  path='../frames/%02d'%j
  if os.path.exists(path+'.mkv'):continue
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(w,h),'-framerate','24','-i','-','-vf','vflip,format=yuv420p','-c:v','libx264','-crf','13','-threads','3','-preset','veryfast',path+'.tmp.mkv'],stdin=subprocess.PIPE)
  for f in range(sec*24,24*(shots[j+1][0] if j+1<len(shots) else 60)):
   t=f/24
   p.stdin.write(draw(cam(t),t))
   if f%24==0:print(f,round(time.time()-start,1),flush=True)
  p.stdin.close()
  assert p.wait()==0
  os.rename(path+'.tmp.mkv',path+'.mkv')

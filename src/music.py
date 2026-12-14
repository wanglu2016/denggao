"""A miniature for string harmonics, breath and moving water. No samples."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
from scipy.ndimage import gaussian_filter1d
S=48000;N=60*S
rng=np.random.default_rng(481)
t=np.arange(N)/S
B=np.zeros((N,2));M=B.copy()
def fade(t,a,b):return np.clip((t-a)/(b-a),0,1)
def noise(n,lo,hi):
 v=sosfilt(butter(3,[lo,hi],fs=S,btype='band',output='sos'),rng.standard_normal(n))
 return v/(v.std()+1e-6)
def interp(x,vals):return np.interp(x,*zip(*vals))
def emit(bus,a,y,p=0,gain=1):
 i=round(a*S);n=min(N-i,len(y))
 if n>0:bus[i:i+n]+=y[:n,None]*np.sqrt([1-p,1+p])*gain
water=interp(t,[(0,.14),(6,.17),(8,.82),(14,.6),(15,.12),(20,.15),(22,.95),(29,1),(32,.16),(40,.21),(43,.08),(60,.09)])
for i in [-1,1]:
 gust=interp(t,[(0,.28),(2,1),(6,.43),(10,.16),(13,.24),(16,1),(18,.59),(20,.95),(22,.35),(27,.3),(33,.7),(40,.5),(46,.66),(50,.16),(53,.055),(57,.34),(60,.2)])*(.98+.14*np.sin(.88*t+i)+.09*np.sin(2.5*t+i))
 y=noise(N,65,350)*.046*gust+noise(N,330,1490)*.021*gust**2+noise(N,1600,6900)*.006*gust
 for k in range(8):
  env=np.sin(.86*t+rng.uniform(0,6)+k*.09*t)**4
  y+=noise(N,180+k*49,721+203*k)*.009*water*env
 y+=water*(.021*noise(N,40,170)+noise(N,3800,11500)*.007)
 emit(B,0,y,i*.74)
for i in range(380):
 a=rng.uniform(0,59.6);v=np.arange(int(S*rng.uniform(.035,.36)))/S
 z=noise(len(v),2600,10000)*np.sin(v/v[-1]*np.pi)**2
 emit(B,a,z,rng.uniform(-.92,.92),rng.uniform(.001,.014)*(.48+water[int(S*a)]))
def sound(a,length,freq,vol,pan,e,pars):
 v=np.arange(round(length*S))/S;hz=interp(v,freq)
 phi=2*np.pi*np.cumsum(hz)/S
 y=sum(g*np.sin(phi*(k+1)+.06*k) for k,g in enumerate(pars))
 emit(M,a,y*interp(v,e),pan,vol)
# distant call, reflected off the opposite bank
for a,f,p in [(1.5,498,-.61),(3.23,435,-.54),(39.1,384,.48)]:
 for dt,g,side in [(0,1,p),(.52,.32,-p),(.89,.15,p*.5)]:
  sound(a+dt,1.98,[(0,.7*f),(.15,.93*f),(.55,f),(1.2,.91*f),(1.43,.68*f),(1.9,.56*f)],.043*g,side,[(0,0),(.18,.68),(.5,1),(1.1,.73),(1.5,.15),(1.9,0)],[1,.16,.04])
for a in [7.76,8.25,10.4,12.84,13.13,23.6,36.05]:
 f=rng.uniform(980,1630)
 sound(a,.54,[(0,f),(.08,1.35*f),(.27,.83*f),(.55,.7*f)],.018,np.sin(a)*.62,[(0,0),(.032,1),(.22,.47),(.53,0)],[1,.21,.17])
def string(sec,n,amp,pan,bend=0):
 v=np.arange(S*7)/S;hz=146.83*2**(n/12)*(1+.009*np.exp(-17*v)+.003*np.sin(v*29)*np.minimum(1,v)+bend*fade(v,.43,.8)*fade(v,2.3,1.85))
 phi=np.cumsum(hz)*(2*np.pi/S);y=np.zeros_like(v)
 for k in range(1,15):
  y+=np.sin(k*phi*(1+k*k*.000043))*np.exp(-v*(.63+.11*k**1.24))*(np.sin(k*1.13)/k**.98)
 y+=noise(len(v),400,3500)*.135*np.exp(-48*v)
 emit(M,sec,y*fade(v,0,.006),pan,amp)
for sec,n,amp in [(0.7,-12,.164),(5.63,7,.087),(6.14,12,.104),(7.15,10,.097),(11.4,5,.092),(13.86,0,.115),(15.25,12,.124),(16.8,17,.08),(17.25,19,.068),(18.72,12,.124),(21,-5,.12),(21.11,7,.133),(24.7,5,.083),(25.48,2,.093),(29.56,-12,.18),(30.36,0,.12),(32.4,7,.102),(35.82,10,.099),(37.02,5,.16),(41.18,-5,.103),(43.15,2,.085),(44,0,.154),(48.2,12,.071),(49.78,7,.09),(53.57,24,.055),(55.07,-12,.165),(55.18,0,.116),(56.7,7,.069)]:
 string(sec,n,amp,np.sin(sec)*.27,.042 if n in (2,7) else 0)
for a,l,f,g in [(24.53,4.83,220,.067),(30.4,4.12,293.66,.065),(34.7,4.74,261.62,.057),(40.64,5.72,196,.066),(46.44,3.22,146.83,.05)]:
 v=np.arange(round(l*S))/S
 y=np.cumsum(f*(1+.004*np.sin(28*v)+.001*noise(len(v),8,26)-.049*np.exp(-8*v)-.02*fade(v,l-.54,l)))*2*np.pi/S
 emit(M,a,(np.sin(y)+.22*np.sin(y*2)+.09*np.sin(y*3)+.047*noise(len(v),530,2240))*fade(v,0,.42)*fade(v,l,l-.91),.12,g)
# small porcelain resonance
for f in [2068,3521,5587]:
 sound(53.59,1.2,[(0,f),(1,f)],.009,.19,[(0,0),(.003,1),(.083,.24),(.41,.034),(1.2,0)],[1])
for i in range(2):
 v=np.arange(S*4)/S;ir=noise(len(v),110,2900)*np.exp(-1.6*v)*fade(v,0,.02);ir/=np.linalg.norm(ir)
 B[:,i]+=.38*fftconvolve(M[:,i],ir,mode='full')[:N]
B+=M;B*=fade(t,0,.68)[:,None]*fade(t,60,57.7)[:,None];B=.86*B/np.abs(B).max()
write('../sound.wav',S,np.int16(B*32767))

from render import *
import subprocess
shots=json.load(open('shots.json'))
def cam(t):
 j=sum(t>=s[0] for s in shots)-1
 sec,a,b=shots[j]
 u=(t-sec)/((shots[j+1][0] if j+1<len(shots) else 60)-sec)
 u=.47*u+.53*(3-2*u)*u*u
 return A(a)*(1-u)+A(b)*u
from pathlib import Path
import hashlib
W,H,FPS,MSAA = 3840,2160,24,4
root=Path('../frames-4k')

def verify(path,expect):
 cmd=['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,nb_read_frames,avg_frame_rate,duration','-of','json',str(path)]
 s=json.loads(subprocess.check_output(cmd))['streams'][0]
 if (s['width'],s['height'],int(s['nb_read_frames']),s['avg_frame_rate'])!=(W,H,expect,'24/1') or abs(float(s['duration'])-expect/FPS) > 1e-5:
  raise RuntimeError(f'Unexpected stream in {path}: {s}')

def segments():
 for j,(sec,_,_) in enumerate(shots):
  end=shots[j+1][0] if j+1<len(shots) else 60
  yield j,sec*FPS,end*FPS,root/f'{j:02}.mp4'

if __name__=='__main__':
 root.mkdir(exist_ok=True)
 import verse
 files=['src/movie.py','src/render.py','src/verse.py','grain.bin','gorge.gz','scene.json','shots.json','common.glsl','main.vert','main.frag','sky.vert','sky.frag']
 signature={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}
 manifest=root/'inputs.json'
 if manifest.exists() and json.loads(manifest.read_text())!=signature:
  raise SystemExit('Source changed. Move ../frames-4k aside first.')
 manifest.write_text(json.dumps(signature,indent=2))
 init(W,H,MSAA)
 start=time.time()
 for j,first,end,path in segments():
  if path.exists():
   verify(path,end-first)
   print('checked',path,flush=True)
   continue
  # Render at native UHD. Offset the subtitle clock before burning in the verse.
  tmp=path.with_suffix('.tmp.mp4')
  vf=f'vflip,scale=iw:ih:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,eq=contrast=1.035:saturation=1.06,setpts=PTS+{first},ass=../frames-4k/verse.ass,fade=t=in:d=0.6,fade=t=out:st=58.8:d=1.2,setpts=PTS-STARTPTS'
  cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-','-vf',vf,'-filter_threads','2','-r',str(FPS),'-fps_mode','cfr','-c:v','libx264','-crf','16','-threads','4','-preset','fast','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-video_track_timescale','24000',str(tmp)]
  with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
   for f in range(first,end):
    raw=draw(cam(f/FPS),f/FPS)
    if len(raw)!=W*H*3:raise ValueError('Wrong frame buffer size')
    p.stdin.write(raw)
    if (f-first)%12==0 or f==end-1:
     print(j,f+1,round(time.time()-start,1),flush=True)
  if p.returncode:raise RuntimeError(p.returncode)
  verify(tmp,end-first)
  tmp.replace(path)
  print('verified',path,end-first,'frames',flush=True)

from movie import segments,root,verify
from pathlib import Path
import subprocess
paths=[]
for j,first,end,path in segments():
 verify(path,end-first)
 paths.append(f'file {path.name}\n')
(root/'list.txt').write_text(''.join(paths))
out=Path('../Denggao-4K.mp4')
temp=out.with_suffix('.tmp.mp4')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(root/'list.txt'),'-i','../sound.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t','60','-metadata','title=登高 · 杜甫 | 4K','-movflags','+faststart',str(temp)],check=True)
verify(temp,1440)
temp.replace(out)

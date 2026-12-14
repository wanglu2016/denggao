from pathlib import Path
import json,subprocess
st=[s[0] for s in json.load(open('shots.json'))]+[60]
lines='风急天高猿啸哀 渚清沙白鸟飞回 无边落木萧萧下 不尽长江滚滚来 万里悲秋常作客 百年多病独登台 艰难苦恨繁霜鬓 潦倒新停浊酒杯 登高'.split()
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Verse,Noto Serif CJK SC,70,&H00E3F3FF,&H000000FF,&H770F1619,&H88091318,0,0,0,0,100,100,9,0,1,1.4,2,2,60,60,62,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for i,l in enumerate(lines):
 a,b=st[i],st[i+1]
 title=r'{\fs92}登高　{\fs48}杜甫' if i==8 else l
 ass+=f'Dialogue: 0,0:00:{a:02d}.30,0:00:{b-1:02d}.88,Verse,,0,0,0,,'+r'{\fad(680,640)\blur0.6}'+title+'\n'
Path('../verse.ass').write_text(ass)
Path('../list.txt').write_text(''.join('file frames/%02d.mkv\n'%i for i in range(9)))
def enc(args):subprocess.run(['ffmpeg','-v','error','-y']+args,check=True)
enc(['-f','concat','-safe','0','-i','../list.txt','-i','../sound.wav','-vf','setpts=N/(24*TB),eq=contrast=1.035:saturation=1.06,ass=../verse.ass,fade=t=in:d=0.6,fade=t=out:st=58.8:d=1.2','-r','24','-fps_mode','cfr','-t','60','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-g','48','-c:a','aac','-b:a','192k','-metadata','title=登高 · 杜甫','-movflags','+faststart','../Denggao.mp4'])
enc(['-i','../Denggao.mp4','-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-preset','fast','-crf','22','-maxrate','2800k','-bufsize','4M','-g','48','-c:a','aac','-b:a','128k','-movflags','+faststart','Denggao.mp4'])

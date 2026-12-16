import subprocess,shutil,json
from pathlib import Path
HOME=Path.home(); SRC=HOME/"workspace/your_files/ai-model-training/creator/v2-100"
OUT=HOME/"workspace/your_files/ai-model-training/creator/v3-nocaption"; OUT.mkdir(parents=True,exist_ok=True)
SONG=next((HOME/"workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
BPM=129.2; BEAT=60/BPM; seg=round(1.5*BEAT,3); n=max(8,round(10.5/seg)); total=seg*n
order=[24,14,26,20,28,34,30,22,36,38]; sat,speed=1.7,1.3
tmp=OUT/"tmp"; shutil.rmtree(tmp,ignore_errors=True); tmp.mkdir(); parts=[]
for i in range(n):
 t=order[i%len(order)] if i<n-1 else order[0]
 shake="crop=516:918:x='12+10*sin(n*2.3)':y='21+10*cos(n*1.9)',scale=540:960," if i>=3 else ""
 vf=(f"setpts=PTS/{speed},fps=30,trim=duration={seg},setpts=PTS-STARTPTS,{shake}"
     f"eq=saturation={sat}:contrast=1.12,hue=h=-8,unsharp=5:5:0.6,vignette=PI/5,format=yuv420p")  # NO captions
 part=tmp/f"s{i:02d}.mp4"
 subprocess.run(["ffmpeg","-y","-v","error","-i",str(SRC/f"moments/m{t}.mp4"),"-vf",vf,"-r","30","-an","-c:v","libx264","-preset","ultrafast","-crf","19",str(part)],check=True); parts.append(part)
lst=tmp/"list.txt"; lst.write_text("".join(f"file '{x}'\n" for x in parts))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),"-ss","54.3","-i",str(SONG),"-t",str(total),"-map","0:v","-map","1:a","-af","loudnorm=I=-13:TP=-1.2,bass=g=3","-c:v","libx264","-preset","ultrafast","-crf","20","-c:a","aac","-movflags","+faststart",str(OUT/"best-edit.mp4")],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","scale=360:-2","-c:v","libx264","-preset","veryfast","-crf","27","-c:a","aac","-movflags","+faststart",str(OUT/"best-edit-small.mp4")],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","fps=1,scale=180:320,tile=4x3","-frames:v","1",str(OUT/"best-edit-sheet.jpg")],check=True)
print("done",total,n)

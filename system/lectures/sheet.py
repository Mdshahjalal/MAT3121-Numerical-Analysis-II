import json, subprocess, sys, glob
from PIL import Image
L=sys.argv[1]; F=glob.glob(f"out/*Lecture {L[1]} -*.mp4")[0]
tl=json.load(open(f'{L}_tl.json')); ch=[c[0] for c in tl['chapters']]+[tl['T']]
ims=[]
for i in range(len(ch)-1):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(ch[i+1]-0.4),"-i",F,"-frames:v","1","-vf","scale=640:-1",f"/tmp/c{i}.jpg"]); ims.append(Image.open(f"/tmp/c{i}.jpg"))
c=Image.new('RGB',(1920,360*((len(ims)+2)//3)))
[c.paste(im,((i%3)*640,(i//3)*360)) for i,im in enumerate(ims)]; c.save(f'/tmp/{L}s.jpg',quality=80)
print(round(tl['T']/60,2),"min")

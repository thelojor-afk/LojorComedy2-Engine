#!/usr/bin/env python3
from pathlib import Path
import math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "external-assets" / "characters" / "toon-characters" / "Male person" / "PNG" / "Poses HD"
OUT = ROOT / "rendered"
FRAMES = OUT / "frames"
OUT.mkdir(exist_ok=True)
FRAMES.mkdir(exist_ok=True)
W,H,FPS,SCENE_SECONDS = 720,1280,24,6
def run(cmd): subprocess.run(cmd, check=True)
def get_pose(name):
    p=ASSETS/f"character_malePerson_{name}.png"
    if not p.exists(): raise FileNotFoundError(p)
    return Image.open(p).convert("RGBA")
poses = {
 "idle":get_pose("idle"), "hurt":get_pose("hurt"), "think":get_pose("think"),
 "talk":get_pose("talk"), "walk":[get_pose(f"walk{i}") for i in range(8)],
 "cheer":get_pose("cheer0")
}
try:
    title_font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",42)
    body_font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",29)
    small_font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",23)
except OSError:
    title_font=body_font=small_font=ImageFont.load_default()
scenes=[
 ("MIMPI BESAR","Frengki punya satu mimpi: mengubah hidupnya menjadi lebih baik.","Aku pasti bisa, asal berani mulai!","idle",(22,48,82),(62,110,143)),
 ("DIEJEK TEMAN","Beberapa orang menertawakan mimpinya. Frengki sempat kehilangan semangat.","Apa benar aku bisa?","hurt",(70,38,58),(150,75,88)),
 ("BERPIKIR ULANG","Ia berhenti sejenak, lalu menyadari satu hal penting.","Kalau tidak mencoba, aku tidak akan pernah tahu.","think",(28,61,73),(60,126,118)),
 ("MULAI MELANGKAH","Frengki mulai belajar dan mencoba sedikit demi sedikit.","Hari ini satu langkah. Besok satu langkah lagi!","walk",(82,55,31),(174,119,58)),
 ("JANGAN TAKUT MEMULAI","Perjalanan belum selesai, tetapi Frengki sudah menjadi lebih berani.","Jangan takut memulai dari bawah. Teruslah melangkah!","cheer",(22,48,75),(32,112,105))
]
def gradient(top,bot):
    im=Image.new("RGB",(W,H))
    d=ImageDraw.Draw(im)
    for y in range(H):
        q=y/(H-1); c=tuple(int(top[k]*(1-q)+bot[k]*q) for k in range(3))
        d.line((0,y,W,y),fill=c)
    return im.convert("RGBA")
def wrap(draw,text,font,maxw):
    out=[]; line=""
    for word in text.split():
        trial=(line+" "+word).strip()
        if draw.textbbox((0,0),trial,font=font)[2] <= maxw: line=trial
        else:
            if line: out.append(line)
            line=word
    if line: out.append(line)
    return out
idx=0
for si,(heading,narration,dialogue,pose_name,c1,c2) in enumerate(scenes):
    pose=poses[pose_name]
    for f in range(FPS*SCENE_SECONDS):
        t=f/(FPS*SCENE_SECONDS)
        bg=gradient(c1,c2); d=ImageDraw.Draw(bg)
        # cinematic soft sun and ground
        d.ellipse((505,135,645,275),fill=(255,220,145,180))
        d.ellipse((-100,800,820,1250),fill=(22,38,45,255))
        d.rounded_rectangle((30,35,690,132),radius=25,fill=(7,14,28,215))
        d.text((55,60),heading,font=title_font,fill=(255,222,130,255))
        # animate full-body character with actual changing poses per scene
        current=poses["walk"][int(t*8)%8] if pose_name=="walk" else pose
        ch=current.copy()
        scale=min(560/ch.height, 510/ch.width)
        ch=ch.resize((int(ch.width*scale),int(ch.height*scale)),Image.Resampling.LANCZOS)
        bob=int(math.sin(t*math.tau*2)*8)
        x=(W-ch.width)//2 + (int((t-.5)*42) if pose_name=="walk" else 0)
        y=300+(570-ch.height)//2+bob
        bg.alpha_composite(ch,(x,y))
        # scene caption panel
        d=ImageDraw.Draw(bg)
        d.rounded_rectangle((28,960,692,1238),radius=28,fill=(5,12,24,235))
        for j,line in enumerate(wrap(d,narration,body_font,590)[:2]):
            d.text((55,990+j*42),line,font=body_font,fill=(230,239,248,255))
        d.rounded_rectangle((50,1090,670,1208),radius=20,fill=(255,255,255,24),outline=(255,255,255,90),width=2)
        for j,line in enumerate(wrap(d,dialogue,small_font,555)[:2]):
            d.text((72,1110+j*35),line,font=small_font,fill=(255,224,137,255))
        bg.convert("RGB").save(FRAMES/f"{idx:05d}.jpg",quality=90)
        idx+=1
silent=OUT/"video_silent.mp4"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",str(FRAMES/"%05d.jpg"),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",str(silent)])
shutil.rmtree(FRAMES)
# Indonesian voiceover generated on GitHub runner
from gtts import gTTS
voice_files=[]
for i,(heading,narration,dialogue,*_) in enumerate(scenes):
    for j,line in enumerate((narration,dialogue)):
        p=OUT/f"voice_{i}_{j}.mp3"
        gTTS(text=line,lang="id",slow=False).save(str(p))
        voice_files.append(p)
concat=OUT/"voices.txt"
concat.write_text("".join(f"file '{p.resolve()}'\n" for p in voice_files))
voice=OUT/"voice.mp3"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-af","aresample=44100,apad=pad_dur=30","-t","30",str(voice)])
music=OUT/"music.wav"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i","sine=frequency=110:duration=30","-f","lavfi","-i","sine=frequency=164:duration=30","-filter_complex","[0:a]volume=0.045[a0];[1:a]volume=0.025[a1];[a0][a1]amix=inputs=2,afade=t=in:st=0:d=2,afade=t=out:st=26:d=4[m]","-map","[m]",str(music)])
final=OUT/"Frengki-Jangan-Takut-Memulai.mp4"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent),"-i",str(voice),"-i",str(music),"-filter_complex","[1:a]volume=1.0[v];[2:a]volume=0.28[m];[v][m]amix=inputs=2:duration=longest[a]","-map","0:v","-map","[a]","-t","30","-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(final)])
print(f"VIDEO_READY={final}")

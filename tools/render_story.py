from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess, math, shutil, os

ROOT=Path.cwd()
POSE=ROOT/"assets"/"Male person"/"PNG"/"Poses HD"
OUT=ROOT/"rendered"
FRAMES=OUT/"frames"
OUT.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
W,H,FPS=720,1280,20
if not POSE.exists(): raise SystemExit(f"Missing pose folder: {POSE}")
files={p.stem.rsplit("_",1)[-1]:p for p in POSE.glob("*.png")}
def get(key):
    p=POSE/f"character_malePerson_{key}.png"
    if not p.exists(): raise SystemExit(f"Missing required character pose: {p.name}")
    return Image.open(p).convert("RGBA")
poses={
 "idle":get("idle"), "talk":get("talk"), "think":get("think"),
 "hurt":get("hurt"), "cheer":get("cheer"),
 "walk":[get(f"walk{i}") for i in range(8)]
}
def font(n,bold=True):
    candidates=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for f in candidates:
        if Path(f).exists(): return ImageFont.truetype(f,n)
    return ImageFont.load_default()
TITLE=font(42); SUB=font(27,False)
story=[
 ("MIMPI BESAR","Frengki punya satu mimpi besar. Ia ingin mengubah hidupnya.","Aku pasti bisa mengubah masa depanku!","idle"),
 ("DIEJEK TEMAN","Namun, tidak semua orang percaya pada mimpinya.","Halah, Frengki! Mimpi saja tinggi, mulai saja belum!","hurt"),
 ("SEMPAT RAGU","Ucapan itu membuat Frengki hampir menyerah. Tapi ia berpikir kembali.","Kalau aku berhenti sekarang, kapan aku akan berhasil?","think"),
 ("MULAI MELANGKAH","Frengki sadar, langkah kecil jauh lebih baik daripada hanya menunggu.","Aku akan mulai hari ini. Sedikit demi sedikit!","walk"),
 ("JANGAN TAKUT MEMULAI","Hari demi hari, ia terus berusaha. Mimpi itu semakin dekat.","Jangan takut memulai dari bawah. Yang penting jangan berhenti!","cheer")
]
def bg(scene,t):
    palettes=[((16,35,66),(76,125,158)),((55,33,62),(160,91,103)),((25,49,76),(104,107,135)),((22,74,74),(76,147,112)),((27,49,76),(44,132,107))]
    a,b=palettes[scene]; im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        q=y/H; c=tuple(round(a[k]*(1-q)+b[k]*q) for k in range(3))
        d.line((0,y,W,y),fill=c)
    d.ellipse((520,135,650,265),fill=(255,222,153))
    d.rectangle((0,940,W,H),fill=(30,54,48))
    # distant layered hills
    d.ellipse((-150,760,430,1080),fill=(36,91,75))
    d.ellipse((300,790,900,1100),fill=(26,78,68))
    # gentle parallax-like clouds
    for x in (80,350,610):
        xx=int((x+t*35)%850)-80
        d.ellipse((xx,300,xx+120,345),fill=(255,255,255))
    return im
def fit_char(pose,maxh=700):
    h=maxh; w=int(pose.width*h/pose.height)
    return pose.resize((w,h),Image.Resampling.LANCZOS)
idx=0
for si,(title,narr,dialogue,kind) in enumerate(story):
    for f in range(8*FPS):
        t=f/(8*FPS); im=bg(si,t).convert("RGBA")
        if kind=="walk": pose=poses["walk"][int(t*8)%8]
        elif kind=="talk": pose=poses["talk"] if int(t*6)%2 else poses["idle"]
        else: pose=poses[kind]
        ch=fit_char(pose,720)
        # Character walks across frame in the walking scene; idle scenes have subtle breathing bob.
        travel=int((t-.5)*230) if kind=="walk" else int(math.sin(t*math.tau*2)*5)
        x=(W-ch.width)//2+travel
        y=300+int(math.sin(t*math.tau*2)*7)
        im.alpha_composite(ch,(x,y))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((28,34,692,118),radius=22,fill=(7,15,27,225))
        d.text((52,54),title,font=TITLE,fill=(255,220,115))
        caption=dialogue if t<.65 else narr
        # wrap caption to 2-3 lines
        words=caption.split(); lines=[]; line=""
        for word in words:
            test=(line+" "+word).strip()
            if d.textbbox((0,0),test,font=SUB)[2]>610:
                lines.append(line); line=word
            else: line=test
        if line: lines.append(line)
        d.rounded_rectangle((26,1045,694,1238),radius=24,fill=(5,12,22,230))
        for j,line in enumerate(lines[:3]):
            d.text((50,1074+j*43),line,font=SUB,fill="white")
        im.convert("RGB").save(FRAMES/f"{idx:05d}.jpg",quality=90); idx+=1
video=OUT/"Frengki-Jangan-Takut-Memulai.mp4"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",str(FRAMES/"%05d.jpg"),"-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p","-an",str(video)],check=True)
# Indonesian TTS: separate narration and character voice tracks, stitched in scene order.
from gtts import gTTS
clips=[]
for i,(title,narr,dialogue,kind) in enumerate(story):
    for j,line in enumerate((narr,dialogue)):
        p=OUT/f"voice_{i}_{j}.mp3"; gTTS(text=line,lang="id",slow=False).save(str(p)); clips.append(p)
concat=OUT/"audio.txt"
concat.write_text("".join(f"file '{p.resolve()}'\n" for p in clips))
voice=OUT/"voice.mp3"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-af","apad=pad_dur=2","-t","40",str(voice)],check=True)
# Original soft instrumental bed, synthesized locally (no copyrighted music).
music=OUT/"music.wav"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i","sine=frequency=110:duration=40","-f","lavfi","-i","sine=frequency=164.81:duration=40","-filter_complex","[0:a]volume=0.035[a];[1:a]volume=0.025[b];[a][b]amix=inputs=2,afade=t=in:st=0:d=2,afade=t=out:st=36:d=4[m]","-map","[m]",str(music)],check=True)
final=OUT/"Frengki-Jangan-Takut-Memulai-FINAL.mp4"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(video),"-i",str(voice),"-i",str(music),"-filter_complex","[1:a]volume=1.0[v];[2:a]volume=0.35[m];[v][m]amix=inputs=2:duration=longest[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(final)],check=True)
print(f"VIDEO_READY={final}")

#!/usr/bin/env python3
"""Frengki cut-out animation: five story beats, articulated limbs, TTS and music."""
from pathlib import Path
import math, subprocess, shutil, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = Path.home() / "LojorComedy2"
OUT = ROOT / "output" / "frengki"
PARTS = OUT / "parts"
W, H, FPS = 720, 1280, 24
DURATION = 7
tts = shutil.which("espeak-ng") or shutil.which("espeak")
try:
    from gtts import gTTS
except ImportError:
    gTTS = None
if not tts and gTTS is None:
    sys.exit("Mesin suara belum tersedia. Jalankan: pip install gTTS")
OUT.mkdir(parents=True, exist_ok=True)

def need(name):
    p = PARTS / name
    if not p.exists():
        sys.exit(f"Aset tidak ditemukan: {p}")
    return Image.open(p).convert("RGBA")

# The prepared Frengki cut-outs are preferred; fall back to the hero kit.
if not (PARTS / "torso.png").exists():
    PARTS = ROOT / "characters" / "hero" / "parts"
def first(*names):
    for n in names:
        p = PARTS / n
        if p.exists():
            return Image.open(p).convert("RGBA")
    sys.exit("Bagian karakter tidak lengkap di " + str(PARTS))

torso = first("torso.png", "body.png")
head = first("head.png")
armL = first("arm_left.png", "arm.png")
armR = first("arm_right.png", "arm.png")
legL = first("leg_left.png", "leg.png")
legR = first("leg_right.png", "leg.png")
handL = first("hand_left.png", "hand.png")
handR = first("hand_right.png", "hand.png")
face_happy = first("head_focus.png", "headFocus.png", "head.png")
face_shock = first("head_shock.png", "headShock.png", "head.png")
face_think = head

def font(size, bold=True):
    candidates = ["/system/fonts/Roboto-Bold.ttf" if bold else "/system/fonts/Roboto-Regular.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    for f in candidates:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def rotate_part(canvas, im, pivot, angle, scale=2.5, anchor=(.5,.08)):
    im = im.resize((max(1,int(im.width*scale)), max(1,int(im.height*scale))), Image.Resampling.LANCZOS)
    # anchor is the joint point measured within the unrotated image
    ax, ay = int(im.width*anchor[0]), int(im.height*anchor[1])
    rotated = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    # Transform anchor around the image centre using the same CCW rotation convention.
    cx, cy = im.width/2, im.height/2
    a = math.radians(angle)
    dx, dy = ax-cx, ay-cy
    rx = dx*math.cos(a) + dy*math.sin(a)
    ry = -dx*math.sin(a) + dy*math.cos(a)
    rcx, rcy = rotated.width/2, rotated.height/2
    pos = (int(pivot[0] - (rcx+rx)), int(pivot[1] - (rcy+ry)))
    canvas.alpha_composite(rotated, pos)

def background(scene, t):
    palettes = [
        ((20,42,78),(72,112,150)), ((65,40,70),(170,92,91)),
        ((20,65,72),(58,128,112)), ((85,58,30),(192,137,66)),
        ((20,45,75),(35,118,110))]
    top, bot = palettes[scene]
    im = Image.new("RGBA",(W,H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        q=y/H
        c=tuple(int(top[k]*(1-q)+bot[k]*q) for k in range(3))+(255,)
        d.line((0,y,W,y),fill=c)
    d.ellipse((520,125,650,255),fill=(255,220,145,230))
    d.rectangle((0,930,W,H),fill=(25,43,48,255))
    # simple scene-specific props
    if scene in (0,4):
        d.rectangle((70,760,650,930),fill=(90,66,48,255))
        d.rectangle((110,700,610,770),fill=(120,90,62,255))
    elif scene == 1:
        for x in (90,590):
            d.ellipse((x-50,690,x+50,790),fill=(35,35,48,255))
    elif scene == 2:
        d.ellipse((500,680,650,830),fill=(245,210,95,100))
    else:
        d.rectangle((90,800,630,840),fill=(125,90,55,255))
    return im

def character(scene, t):
    im=Image.new("RGBA",(W,H),(0,0,0,0))
    bob=math.sin(t*math.tau)*7
    cx=360
    hip=(cx,790+bob)
    scale=2.65
    # leg swing changes by scene; hips are fixed to keep feet grounded.
    phase=t*math.tau
    if scene == 3:
        swing=math.sin(phase)*32
    else:
        swing=math.sin(phase)*5
    rotate_part(im, legL, (cx-28,hip[1]), -12-swing, scale, (.5,.08))
    rotate_part(im, legR, (cx+28,hip[1]), 12+swing, scale, (.5,.08))
    # torso and head
    body=torso.resize((int(torso.width*scale),int(torso.height*scale)),Image.Resampling.LANCZOS)
    im.alpha_composite(body,(cx-body.width//2,int(565+bob)))
    face = face_shock if scene==1 else face_happy if scene==4 else face_think if scene==2 else head
    hd=face.resize((int(face.width*scale),int(face.height*scale)),Image.Resampling.LANCZOS)
    im.alpha_composite(hd,(cx-hd.width//2,int(330+bob)))
    # shoulders and hands; raised arms in climax and encouragement.
    left_angle,right_angle = {
        0:(-28,28), 1:(42,-42), 2:(-62,12), 3:(-18,18), 4:(-115,115)
    }[scene]
    if scene==3:
        left_angle += math.sin(phase)*24
        right_angle -= math.sin(phase)*24
    shoulderL=(cx-75,int(600+bob))
    shoulderR=(cx+75,int(600+bob))
    rotate_part(im,armL,shoulderL,left_angle,scale,(.5,.08))
    rotate_part(im,armR,shoulderR,right_angle,scale,(.5,.08))
    return im

scenes=[
 ("MIMPI BESAR","Aku punya mimpi besar. Suatu hari, hidupku harus berubah!","Aku ingin membuktikan bahwa orang biasa juga bisa berhasil."),
 ("DIEJEK TEMAN","Halah, Frengki! Mimpi saja tinggi, mulai saja belum!","Ejekan itu sempat membuat Frengki terdiam."),
 ("JANGAN MENYERAH","Aku memang belum bisa. Tapi bukan berarti aku tidak akan pernah bisa!","Ia menarik napas dan memilih untuk mencoba lagi."),
 ("MULAI MELANGKAH","Tidak harus langsung hebat. Hari ini aku cukup menjadi lebih baik dari kemarin!","Sedikit demi sedikit, Frengki mulai bergerak maju."),
 ("BUKTI NYATA","Jangan takut memulai dari bawah. Yang penting jangan berhenti melangkah!","Mimpi tidak terwujud karena menunggu. Mimpi terwujud karena tindakan.")
]
font_title=font(42); font_sub=font(30,False)
tmp=OUT/"frames"; tmp.mkdir(exist_ok=True)
frame_index=0
for si,(title,dialogue,narration) in enumerate(scenes):
    # voice rendered separately below; each scene animates the character continuously
    for fi in range(DURATION*FPS):
        t=fi/(DURATION*FPS)
        frame=background(si,t)
        frame.alpha_composite(character(si,t))
        d=ImageDraw.Draw(frame)
        d.rounded_rectangle((28,34,692,126),radius=22,fill=(5,12,24,220))
        d.text((52,57),title,font=font_title,fill=(255,220,105))
        caption = dialogue if t < .72 else narration
        words=caption.split(); lines=[]; line=""
        for word in words:
            test=(line+" "+word).strip()
            if d.textbbox((0,0),test,font=font_sub)[2] > 610:
                lines.append(line); line=word
            else: line=test
        if line: lines.append(line)
        d.rounded_rectangle((28,1050,692,1235),radius=24,fill=(4,10,18,225))
        for j,line in enumerate(lines[:3]):
            d.text((52,1080+j*42),line,font=font_sub,fill="white")
        frame.convert("RGB").save(tmp/f"{frame_index:05d}.jpg",quality=88)
        frame_index += 1

silent=OUT/"Frengki-motion-silent.mp4"
# Encode numbered frames after rendering; frames are written incrementally to save RAM.
cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",str(tmp/"%05d.jpg"),"-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p",str(silent)]
subprocess.run(cmd,check=True)
shutil.rmtree(tmp)

# Local offline Indonesian speech. Try espeak-ng, then espeak.
final=OUT/"Frengki-Jangan-Takut-Memulai.mp4"
audio_parts=[]
for i,(_,line,narr) in enumerate(scenes):
    for j,textline in enumerate((line,narr)):
        if tts:
            wav=OUT/f"tts_{i}_{j}.wav"
            subprocess.run([tts,"-v","id","-s","145","-a","165","-w",str(wav),textline],
                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
        else:
            wav=OUT/f"tts_{i}_{j}.mp3"
            gTTS(text=textline, lang="id").save(str(wav))
        audio_parts.append(wav)

concat=OUT/"voice-list.txt"
concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in audio_parts))
voice=OUT/"voice-track.wav"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),
                "-ac","2","-ar","44100",str(voice)],check=True)

music=OUT/"music.wav"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i",
                "sine=frequency=110:duration=35","-f","lavfi","-i","sine=frequency=164:duration=35",
                "-filter_complex","[0:a]volume=0.035[a0];[1:a]volume=0.022[a1];[a0][a1]amix=inputs=2,afade=t=in:st=0:d=2,afade=t=out:st=32:d=3[m]",
                "-map","[m]",str(music)],check=True)
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent),"-i",str(voice),"-i",str(music),
                "-filter_complex","[1:a]volume=1.0[v];[2:a]volume=0.45[m];[v][m]amix=inputs=2:duration=first[a]",
                "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(final)],check=True)

downloads=Path.home()/"storage"/"downloads"
downloads.mkdir(parents=True,exist_ok=True)
shutil.copy2(final,downloads/final.name)
print("SELESAI:",final)
print("SALINAN:",downloads/final.name)

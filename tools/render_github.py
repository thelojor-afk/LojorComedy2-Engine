#!/usr/bin/env python3
"""Render a moving, layered character from the modular CC0 character parts."""
from pathlib import Path
import math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
PARTS=ROOT/"external-assets/characters/toon-characters/Male person/PNG/Parts HD"
OUT=ROOT/"rendered"; FRAMES=OUT/"frames"
W,H,FPS,SECONDS=720,1280,24,8
SCALE=2.45
OUT.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)
def run(cmd): subprocess.run(cmd,check=True)
def load(name):
    p=PARTS/name
    if not p.exists(): raise FileNotFoundError(f"Missing character part: {p}")
    return Image.open(p).convert("RGBA").resize((round(Image.open(p).width*SCALE),round(Image.open(p).height*SCALE)),Image.Resampling.LANCZOS)
parts={n:load(n) for n in ["arm.png","body.png","hand.png","head.png","headFocus.png","headShock.png","leg.png","legBend.png"]}
def layer_part(canvas,im,xy,angle=0,pivot=None,flip=False):
    if flip: im=Image.Transpose.FLIP_LEFT_RIGHT and im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    layer=Image.new("RGBA",canvas.size,(0,0,0,0)); layer.alpha_composite(im,xy)
    if angle:
        layer=layer.rotate(angle,resample=Image.Resampling.BICUBIC,center=pivot or (xy[0]+im.width//2,xy[1]+im.height//2))
    canvas.alpha_composite(layer)
def font(size,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p,size)
def lines(draw,s,f,maxw):
    out=[]; cur=""
    for word in s.split():
        test=(cur+" "+word).strip()
        if draw.textbbox((0,0),test,font=f)[2] <= maxw: cur=test
        else:
            if cur: out.append(cur)
            cur=word
    if cur: out.append(cur)
    return out
def draw_character(bg,cx,base,t,mode,expression):
    bob=math.sin(t*math.tau*1.2)*5
    x=int(cx); y=int(base+bob)
    # limbs pivot at shoulder and hip; alternating rotations create an actual articulated walk cycle
    walk=math.sin(t*math.tau*1.6) if mode=="walk" else 0
    arm_a=32*walk if mode=="walk" else (18*math.sin(t*math.tau) if mode=="talk" else 5*math.sin(t*math.tau*.6))
    arm_b=-32*walk if mode=="walk" else (-18*math.sin(t*math.tau) if mode=="talk" else -4)
    leg_a=-27*walk if mode=="walk" else 0
    leg_b=27*walk if mode=="walk" else 0
    # back leg and arm
    layer_part(bg,parts["leg.png"],(x-56,y-12),leg_a,(x-38,y-10))
    layer_part(bg,parts["leg.png"],(x+17,y-12),leg_b,(x+35,y-10),True)
    layer_part(bg,parts["arm.png"],(x-84,y-222),arm_a,(x-65,y-211))
    layer_part(bg,parts["arm.png"],(x+43,y-222),arm_b,(x+62,y-211),True)
    # torso, hands, neck/head
    layer_part(bg,parts["body.png"],(x-91,y-224))
    layer_part(bg,parts["hand.png"],(x-89,y-105+int(8*math.sin(t*math.tau))),arm_a*.5,(x-72,y-99))
    layer_part(bg,parts["hand.png"],(x+45,y-105+int(-8*math.sin(t*math.tau))),arm_b*.5,(x+61,y-99),True)
    head=parts[expression]
    layer_part(bg,head,(x-76,y-355),2*math.sin(t*math.tau*.4),(x,y-315))
def background(top,bottom):
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im)
    for yy in range(H):
        q=yy/H; c=tuple(round(top[i]*(1-q)+bottom[i]*q) for i in range(3))+(255,)
        d.line((0,yy,W,yy),fill=c)
    d.ellipse((500,130,660,290),fill=(255,221,150,190))
    d.rectangle((0,920,W,H),fill=(18,35,43,255))
    d.ellipse((-160,850,900,1110),fill=(33,62,57,255))
    return im
scenes=[
("MIMPI BESAR","Frengki punya mimpi besar. Ia ingin mengubah hidupnya, tetapi ia tahu semua perjalanan harus dimulai dari satu langkah.","Aku ingin mencoba sesuatu yang lebih baik!","idle","head.png",(25,52,83),(73,121,147)),
("KATA ORANG","Saat ia bercerita, beberapa orang justru meremehkannya. Frengki sempat merasa kecil dan ragu pada dirinya sendiri.","Apa aku benar-benar mampu?","talk","headShock.png",(67,39,60),(145,77,91)),
("PILIHAN","Frengki menarik napas. Ia sadar bahwa menunggu sampai sempurna hanya akan membuatnya diam di tempat.","Aku tidak harus langsung hebat. Aku hanya harus mulai.","talk","headFocus.png",(29,65,75),(61,126,118)),
("LANGKAH PERTAMA","Ia mulai belajar, berlatih, dan memperbaiki kesalahan. Sedikit demi sedikit, keberaniannya tumbuh.","Satu langkah hari ini lebih baik daripada tidak bergerak sama sekali!","walk","headFocus.png",(83,55,31),(175,119,58)),
("TERUS MELANGKAH","Frengki belum sampai di tujuan. Namun kini ia tidak lagi takut memulai. Ia tahu bahwa kemajuan datang dari keberanian untuk mencoba.","Jangan takut memulai. Terus melangkah!","talk","head.png",(23,52,78),(37,119,106))]
idx=0
for si,(title,narr,dialog,mode,expr,c1,c2) in enumerate(scenes):
    for f in range(FPS*SECONDS):
        t=f/(FPS*SECONDS)
        im=background(c1,c2); d=ImageDraw.Draw(im)
        # atmospheric foreground and character movement
        cx=360+(int(42*math.sin(t*math.tau*.55)) if mode=="walk" else 0)
        draw_character(im,cx,900,t,mode,expr)
        # cinematic top title panel
        d.rounded_rectangle((34,42,686,140),radius=24,fill=(5,13,24,155),outline=(255,255,255,70),width=2)
        d.text((60,72),title,font=font(38,True),fill="white",stroke_width=1,stroke_fill=(0,0,0))
        # dialogue card with readable text
        d.rounded_rectangle((34,1015,686,1228),radius=26,fill=(4,10,18,225),outline=(255,255,255,85),width=2)
        d.text((62,1040),"FRENGKI",font=font(20,True),fill=(255,205,105))
        yy=1080
        for ln in lines(d,dialog,font(27,True),570):
            d.text((62,yy),ln,font=font(27,True),fill="white"); yy+=39
        # subtitle strip
        sub=lines(d,narr,font(20),620)
        d.rounded_rectangle((38,910,682,1000),radius=18,fill=(0,0,0,145))
        for k,ln in enumerate(sub[:2]): d.text((58,925+k*29),ln,font=font(20),fill=(245,245,245))
        im.convert("RGB").save(FRAMES/f"{idx:05d}.jpg",quality=90); idx+=1
silent=OUT/"silent.mp4"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",str(FRAMES/"%05d.jpg"),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",str(silent)])
shutil.rmtree(FRAMES)
from gtts import gTTS
voice_parts=[]
for i,(title,narr,dialog,*_) in enumerate(scenes):
    for j,txt in enumerate((narr,dialog)):
        p=OUT/f"voice_{i}_{j}.mp3"; gTTS(text=txt,lang="id").save(str(p)); voice_parts.append(p)
concat=OUT/"voices.txt"; concat.write_text("".join(f"file '{p.resolve()}'\n" for p in voice_parts))
voice=OUT/"voice.mp3"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-af","aresample=44100,apad","-t",str(SECONDS*len(scenes)),str(voice)])
music=OUT/"music.wav"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i",f"sine=frequency=110:duration={SECONDS*len(scenes)}","-af","volume=0.035,afade=t=in:st=0:d=2,afade=t=out:st=36:d=4",str(music)])
final=OUT/"Frengki-Jangan-Takut-Memulai.mp4"
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent),"-i",str(voice),"-i",str(music),"-filter_complex","[1:a]volume=1.0[v];[2:a]volume=0.35[m];[v][m]amix=inputs=2:duration=first[a]","-map","0:v","-map","[a]","-t",str(SECONDS*len(scenes)),"-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(final)])
print(f"VIDEO_READY={final}")

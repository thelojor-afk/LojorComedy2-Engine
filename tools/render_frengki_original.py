#!/usr/bin/env python3
"""Render Frengki from the project's original 13 layered PNG parts."""
from pathlib import Path
import math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
PARTS=ROOT/"output/frengki/parts"
OUT=ROOT/"rendered"
FRAMES=OUT/"frames"
W,H,FPS,SCENE_SECONDS=720,1280,24,8
S=3.6
OUT.mkdir(exist_ok=True); FRAMES.mkdir(exist_ok=True)

def cmd(args):
    subprocess.run(args,check=True)

def load(name):
    p=PARTS/name
    if not p.exists(): raise FileNotFoundError(f"Required Frengki asset missing: {p}")
    im=Image.open(p).convert("RGBA")
    return im.resize((round(im.width*S),round(im.height*S)),Image.Resampling.LANCZOS)

P={n:load(n) for n in [
 "arm_left.png","arm_right.png","hand_left.png","hand_right.png",
 "head.png","head_focus.png","head_shock.png",
 "leg_bend_left.png","leg_bend_right.png","leg_left.png","leg_right.png",
 "torso.png","torso_back.png"
]}

def font(sz,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p,sz)

def wrap(draw,text,f,maxw):
    out=[]; line=""
    for word in text.split():
        test=(line+" "+word).strip()
        if draw.textbbox((0,0),test,font=f)[2] <= maxw: line=test
        else:
            if line: out.append(line)
            line=word
    if line: out.append(line)
    return out

def part(canvas,name,xy,angle=0,pivot=None,flip=False):
    im=P[name]
    if flip: im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if angle:
        center=pivot if pivot else (im.width//2,im.height//2)
        im=im.rotate(angle,resample=Image.Resampling.BICUBIC,center=center)
    canvas.alpha_composite(im,(int(xy[0]),int(xy[1])))

def make_bg(c1,c2,scene,t):
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        q=y/H
        c=tuple(round(c1[i]*(1-q)+c2[i]*q) for i in range(3))+(255,)
        d.line((0,y,W,y),fill=c)
    # Soft cinematic light and layered environment
    d.ellipse((495,130,660,295),fill=(255,225,166,105))
    d.ellipse((-190,790,900,1180),fill=(16,37,43,255))
    d.ellipse((-80,870,850,1210),fill=(30,66,58,255))
    for i in range(7):
        xx=(i*137+scene*51)%780-30
        d.ellipse((xx,850-(i%3)*32,xx+10,860-(i%3)*32),fill=(210,224,180,90))
    return im

def character(canvas,frame,mode,expression,scene):
    t=frame/FPS
    walk=math.sin(t*math.tau*1.45) if mode=="walk" else 0
    bob=math.sin(t*math.tau*1.45)*7 if mode in ("walk","talk") else math.sin(t*math.tau*.65)*3
    cx=360+(int(28*math.sin(t*math.tau*.4)) if mode=="walk" else 0)
    top=250+int(bob)
    # Feet / legs. Bend artwork alternates with the gait for a visible knee bend.
    left_name="leg_bend_left.png" if mode=="walk" and walk>0 else "leg_left.png"
    right_name="leg_bend_right.png" if mode=="walk" and walk<0 else "leg_right.png"
    leg_l=-24*walk if mode=="walk" else 0
    leg_r=24*walk if mode=="walk" else 0
    part(canvas,left_name,(cx-120,top+650),leg_l,(P[left_name].width//2,8))
    part(canvas,right_name,(cx+8,top+650),leg_r,(P[right_name].width//2,8),True)
    # Arms rotate at the shoulder; hand sprites follow the wrists.
    swing=34*walk if mode=="walk" else (16*math.sin(t*math.tau*.8) if mode=="talk" else 5*math.sin(t*math.tau*.35))
    arm_y=top+390
    left_x=cx-205; right_x=cx+55
    part(canvas,"arm_left.png",(left_x,arm_y),-swing,(P["arm_left.png"].width//2,8))
    part(canvas,"arm_right.png",(right_x,arm_y),swing,(P["arm_right.png"].width//2,8),True)
    # Main body and hands sit above the rear limbs.
    torso="torso_back.png" if mode=="turn" else "torso.png"
    part(canvas,torso,(cx-137,top+365))
    hand_y=arm_y+P["arm_left.png"].height-18
    part(canvas,"hand_left.png",(left_x-1,hand_y+int(5*math.sin(t*math.tau))),-swing*.45)
    part(canvas,"hand_right.png",(right_x+P["arm_right.png"].width-3,hand_y-int(5*math.sin(t*math.tau))),swing*.45,flip=True)
    # Expression changes are actual alternate Frengki head artwork.
    head_name={"normal":"head.png","focus":"head_focus.png","shock":"head_shock.png"}.get(expression,"head.png")
    head_x=cx-P[head_name].width//2
    part(canvas,head_name,(head_x,top),2*math.sin(t*math.tau*.3),(P[head_name].width//2,P[head_name].height-10))

SCENES=[
 ("JANGAN TAKUT MEMULAI","Setiap perubahan besar selalu dimulai dari sebuah keinginan kecil.","Aku punya mimpi. Aku ingin mencoba!","idle","normal",(22,48,75),(76,122,143)),
 ("KETIKA DIREMEHKAN","Tidak semua orang percaya pada mimpi Frengki. Kata-kata itu membuatnya sempat ragu.","Apa aku bisa melakukannya?","talk","shock",(65,37,57),(143,75,89)),
 ("BERANI MEMILIH","Frengki sadar, menunggu sempurna hanya membuatnya tidak pernah bergerak.","Aku akan mulai dari yang aku bisa.","talk","focus",(27,61,72),(66,126,116)),
 ("LANGKAH PERTAMA","Ia belajar, mencoba, gagal, lalu memperbaiki diri. Setiap hari ia menjadi sedikit lebih baik.","Pelan-pelan, yang penting terus maju!","walk","focus",(78,51,29),(172,119,62)),
 ("TERUS MELANGKAH","Tujuannya belum tercapai. Tetapi Frengki sudah mengalahkan rasa takut untuk memulai.","Jangan takut memulai. Ayo melangkah!","walk","normal",(22,49,76),(39,111,103)),
]

def main():
    index=0
    for si,(title,narr,dialog,mode,expr,c1,c2) in enumerate(SCENES):
        for f in range(FPS*SCENE_SECONDS):
            t=f/(FPS*SCENE_SECONDS)
            im=make_bg(c1,c2,si,t)
            character(im,f,mode,expr,si)
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((30,38,690,130),radius=22,fill=(3,12,23,175),outline=(255,255,255,65),width=2)
            d.text((55,63),title,font=font(34,True),fill="white")
            d.rounded_rectangle((34,916,686,1000),radius=18,fill=(0,0,0,145))
            for j,line in enumerate(wrap(d,narr,font(19),600)[:2]):
                d.text((55,930+j*27),line,font=font(19),fill=(244,245,245))
            d.rounded_rectangle((30,1020,690,1235),radius=24,fill=(4,10,18,225),outline=(255,255,255,75),width=2)
            d.text((58,1044),"FRENGKI",font=font(20,True),fill=(255,205,105))
            for j,line in enumerate(wrap(d,dialog,font(27,True),570)[:3]):
                d.text((58,1083+j*39),line,font=font(27,True),fill="white")
            im.convert("RGB").save(FRAMES/f"{index:05d}.jpg",quality=91)
            index+=1
    silent=OUT/"silent.mp4"
    cmd(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",str(FRAMES/"%05d.jpg"),"-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",str(silent)])
    shutil.rmtree(FRAMES)
    from gtts import gTTS
    voice_files=[]
    for i,(title,narr,dialog,*_) in enumerate(SCENES):
        p=OUT/f"voice_{i}.mp3"
        gTTS(text=f"{narr} {dialog}",lang="id",slow=False).save(str(p))
        voice_files.append(p)
    concat=OUT/"voices.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in voice_files))
    voice=OUT/"voice.mp3"
    cmd(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-af","aresample=44100,apad","-t",str(len(SCENES)*SCENE_SECONDS),str(voice)])
    music=OUT/"music.wav"
    cmd(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i",f"sine=frequency=110:duration={len(SCENES)*SCENE_SECONDS}","-af","volume=0.025,afade=t=in:st=0:d=2,afade=t=out:st=36:d=4",str(music)])
    final=OUT/"Frengki-Jangan-Takut-Memulai.mp4"
    cmd(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent),"-i",str(voice),"-i",str(music),"-filter_complex","[1:a]volume=1.0[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=first[a]","-map","0:v","-map","[a]","-t",str(len(SCENES)*SCENE_SECONDS),"-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(final)])
    print(f"VIDEO_READY={final}")
if __name__=="__main__": main()

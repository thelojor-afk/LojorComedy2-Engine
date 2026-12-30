from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import subprocess, sys

ROOT=Path.home()/"LojorComedy2"
OUT=ROOT/"output/frengki"
ASSET=ROOT/"2d-assets/characters/oga-game-character/char_source_2.0_unpacked"
POSE=ASSET/"Poses"
OUT.mkdir(parents=True,exist_ok=True)

def font(n):
    for p in ["/system/fonts/Roboto-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p,n)
    return ImageFont.load_default()

scenes=[
("MIMPI BESAR","Suatu hari aku harus sukses! Aku ingin membuktikan orang biasa juga bisa punya masa depan luar biasa!","talk","Setiap perjalanan besar dimulai dari sebuah mimpi."),
("DIEJEK TEMAN","Frengki, bangun! Kamu kalau bangun pagi saja kalah sama ayam!","think","Tidak semua orang akan percaya pada impianmu."),
("JANGAN MENYERAH","Aku mungkin belum berhasil. Tapi aku bisa belajar dan mencoba lagi!","idle","Kegagalan bukan alasan untuk berhenti."),
("COBA LAGI","Hari ini aku lebih pintar daripada kemarin! Pelan-pelan, yang penting terus maju!","walk0","Frengki memilih bangkit dan bekerja keras."),
("BUKTI NYATA","Jangan malu memulai dari bawah. Jangan takut gagal. Kesuksesan datang kepada mereka yang mau bangkit!","idle","Jangan pernah menyerah pada mimpi.")
]

def find_pose(name):
    hits=list(ASSET.rglob(name+".png"))
    return hits[0] if hits else None

poses={}
for _,_,name,_ in scenes:
    p=find_pose(name)
    if p: poses[name]=Image.open(p).convert("RGBA")

if not poses:
    sys.exit("Tidak ditemukan PNG pose di "+str(ASSET))

for i,(title,dialogue,pose,subtitle) in enumerate(scenes):
    top=[(25,55,95),(70,48,75),(20,75,90),(95,65,35),(20,45,85)][i]
    bottom=[(80,145,175),(190,105,80),(70,160,130),(220,160,70),(40,130,120)][i]
    im=Image.new("RGB",(720,1280))
    px=im.load()
    for y in range(1280):
        t=y/1280
        c=tuple(int(top[k]*(1-t)+bottom[k]*t) for k in range(3))
        for x in range(720): px[x,y]=c
    d=ImageDraw.Draw(im)
    d.ellipse((510,140,650,280),fill=(255,220,130))
    d.rectangle((0,850,720,1280),fill=(30,55,55))
    sprite=poses.get(pose,next(iter(poses.values()))).copy()
    sprite.thumbnail((480,650))
    im.paste(sprite,(360-sprite.width//2,370),sprite)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,35,690,155),radius=24,fill=(10,15,25))
    d.text((55,68),title,font=font(42),fill=(255,220,90))
    d.rounded_rectangle((30,1010,690,1235),radius=24,fill=(10,15,25))
    words=subtitle.split()
    lines=[]; line=""
    for word in words:
        test=(line+" "+word).strip()
        if d.textbbox((0,0),test,font=font(29))[2]>590:
            lines.append(line); line=word
        else: line=test
    if line: lines.append(line)
    for j,s in enumerate(lines[:3]):
        d.text((55,1050+j*43),s,font=font(29),fill="white")
    im.save(OUT/f"scene{i+1}.png")
    wav=OUT/f"voice{i+1}.wav"
    r=subprocess.run(["espeak","-v","id","-s","145","-a","175","-w",str(wav),dialogue],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if r.returncode or not wav.exists() or wav.stat().st_size<1000:
        subprocess.run(["espeak","-s","145","-w",str(wav),dialogue],check=True)
print("5 adegan dan 5 suara selesai.")

#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

ROOT="$HOME/LojorComedy2"
OUT="$ROOT/output"
ENGINE="$ROOT/open-bone"
VIDEO="$OUT/walker.mp4"
mkdir -p "$OUT" "$ROOT/stories"

clear
echo "========================================"
echo "       LOJOR COMEDY 2.0"
echo "       AUTOMATIC STORY ENGINE"
echo "========================================"
echo
read -r -p "Masukkan prompt cerita komedi: " STORY

if [ -z "$STORY" ]; then
  echo "Prompt cerita tidak boleh kosong."
  exit 1
fi

if [ ! -f "$VIDEO" ]; then
  echo "Membuat animasi karakter OpenBone..."
  cd "$ENGINE"
  pnpm --config.verifyDepsBeforeRun=false cli export \
    examples/walker.obone --format mp4 --animation walk \
    --out "$OUT/"
fi

if [ ! -f "$VIDEO" ]; then
  echo "Gagal menemukan video karakter."
  exit 1
fi

STAMP="$(date +%Y%m%d_%H%M%S)"
WORK="$OUT/production_$STAMP"
mkdir -p "$WORK"

printf '%s\n' "$STORY" > "$WORK/story.txt"

echo
echo "[1/4] Menyusun materi cerita..."

python - "$STORY" "$WORK" <<'PY'
import sys, json, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

story = sys.argv[1]
work = Path(sys.argv[2])

# Pecah prompt menjadi enam bagian untuk rancangan adegan.
words = story.split()
chunks = []
for i in range(6):
    a = round(i * len(words) / 6)
    b = round((i + 1) * len(words) / 6)
    chunks.append(" ".join(words[a:b]))

scenes = []
for i, chunk in enumerate(chunks):
    scenes.append({
        "scene": i + 1,
        "duration_seconds": 10,
        "story_text": chunk if chunk else story,
        "animation": "walk",
        "character": "walker"
    })

(work / "scenes.json").write_text(
    json.dumps(scenes, ensure_ascii=False, indent=2)
)

# Buat kartu cerita untuk video.
W, H = 720, 1280
im = Image.new("RGB", (W, H))
pix = im.load()
for y in range(H):
    t = y / H
    color = (
        int(15 + 15*t),
        int(27 + 20*t),
        int(45 + 35*t)
    )
    for x in range(W):
        pix[x, y] = color

draw = ImageDraw.Draw(im)
font_path = "/system/fonts/Roboto-Bold.ttf"
try:
    title_font = ImageFont.truetype(font_path, 48)
    body_font = ImageFont.truetype("/system/fonts/Roboto-Regular.ttf", 29)
except:
    title_font = ImageFont.load_default()
    body_font = ImageFont.load_default()

draw.text((42, 55), "LOJOR COMEDY 2.0", font=title_font, fill="white")
draw.text((44, 125), "CERITA OTOMATIS", font=body_font, fill="#ffc66d")

# Teks prompt dibungkus agar terbaca.
lines = textwrap.wrap(story, width=35)
y = 205
for line in lines[:12]:
    draw.text((45, y), line, font=body_font, fill="white")
    y += 43

draw.rounded_rectangle(
    (35, 790, 685, 870),
    radius=20,
    fill="#263b52"
)
draw.text((55, 810), "ANIMASI KARAKTER OPENBONE", font=body_font, fill="white")
im.save(work / "background.png")
print("Enam bagian adegan disiapkan.")
PY

echo "[2/4] Menyiapkan animasi dan latar..."

echo "[3/4] Merender video vertikal 60 detik..."

ffmpeg -hide_banner -loglevel error -y \
  -stream_loop -1 -i "$VIDEO" \
  -loop 1 -framerate 24 -i "$WORK/background.png" \
  -filter_complex \
  "[0:v]scale=600:-2:flags=lanczos,fps=24,setsar=1[char]; \
   [1:v]scale=720:1280[bg]; \
   [bg][char]overlay=(W-w)/2:880:shortest=1, \
   drawtext=text='LOJOR COMEDY 2.0':fontcolor=white:fontsize=25:x=40:y=1190[v]" \
  -map "[v]" -an -t 60 -r 24 \
  -c:v libx264 -preset ultrafast -crf 24 \
  -pix_fmt yuv420p \
  "$WORK/lojor-comedy.mp4"

echo "[4/4] Menyimpan hasil..."

cp "$WORK/story.txt" "$OUT/last-story.txt"
cp "$WORK/scenes.json" "$OUT/last-scenes.json"

echo
echo "========================================"
echo "         PRODUKSI SELESAI"
echo "========================================"
ls -lh "$WORK/lojor-comedy.mp4"
echo "Video: $WORK/lojor-comedy.mp4"
echo "Naskah: $WORK/story.txt"
echo "Adegan: $WORK/scenes.json"
echo
echo "Buka video:"
echo "termux-open '$WORK/lojor-comedy.mp4'"

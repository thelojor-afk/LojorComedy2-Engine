#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

ROOT="$HOME/LojorComedy2"
ASSETS="$ROOT/2d-assets/characters/toon-characters/Female adventurer/PNG"
ENGINE="$ROOT/open-bone"
OUT="$ROOT/output"
CHARS="$ROOT/characters/hero"

mkdir -p "$OUT" "$CHARS/parts" "$ROOT/stories" "$ROOT/assets/music" "$ROOT/assets/sfx"

echo "======================================"
echo "       LOJOR COMEDY 2.0 BUILDER"
echo "======================================"

command -v python >/dev/null
command -v ffmpeg >/dev/null
command -v node >/dev/null

if [ ! -f "$ENGINE/examples/walker.obone" ]; then
  echo "ERROR: OpenBone tidak ditemukan."
  exit 1
fi

if [ ! -d "$ASSETS/Parts HD" ]; then
  echo "ERROR: Aset karakter tidak ditemukan."
  exit 1
fi

echo "[1/5] Menyiapkan aset karakter CC0..."
cp -f "$ASSETS/Parts HD/"*.png "$CHARS/parts/"

echo "[2/5] Memeriksa aset..."
python - <<'PY'
from pathlib import Path
from PIL import Image

root = Path.home() / "LojorComedy2"
parts = root / "characters/hero/parts"
report = []

for p in sorted(parts.glob("*.png")):
    im = Image.open(p).convert("RGBA")
    report.append({
        "name": p.name,
        "width": im.width,
        "height": im.height
    })

print("Jumlah bagian karakter:", len(report))
for x in report:
    print(x["name"], x["width"], "x", x["height"])

(root / "characters/hero/parts.json").write_text(
    __import__("json").dumps(report, indent=2)
)
PY

echo "[3/5] Menguji engine OpenBone..."
cd "$ENGINE"
pnpm --config.verifyDepsBeforeRun=false cli validate examples/walker.obone

echo "[4/5] Membuat video animasi uji..."
pnpm --config.verifyDepsBeforeRun=false cli export examples/walker.obone \
  --format mp4 --animation walk --out "$OUT/"

echo "[5/5] Membuat laporan..."
cd "$ROOT"

cat > "$OUT/BUILD-REPORT.txt" <<EOF
LOJOR COMEDY 2.0
Build: berhasil
Engine: OpenBone
Karakter: Female Adventurer CC0
Aset: $CHARS/parts
Video uji: $OUT/walker.mp4
Resolusi target: 720x1280
FPS target: 24
Durasi target: 60 detik
Audio: multi-voice (pipeline berikutnya)
EOF

echo
echo "======================================"
echo "BUILD SELESAI"
echo "======================================"
ls -lh "$OUT"
echo
echo "Laporan: $OUT/BUILD-REPORT.txt"

#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$HOME/LojorComedy2"
OUT="$HOME/LojorComedy2/output/frengki"
python tools/frengki.py
for n in 1 2 3 4 5; do
  echo "Merender adegan $n/5..."
  ffmpeg -hide_banner -loglevel error -y \
    -loop 1 -framerate 24 -i "$OUT/scene$n.png" \
    -i "$OUT/voice$n.wav" \
    -vf "scale=720:1280,zoompan=z='min(zoom+0.0005,1.06)':d=288:s=720x1280:fps=24" \
    -af "apad,atrim=duration=12" -t 12 \
    -c:v libx264 -preset ultrafast -pix_fmt yuv420p \
    -c:a aac -b:a 128k -shortest "$OUT/clip$n.mp4"
done
printf "file '%s'\n" "$OUT/clip1.mp4" "$OUT/clip2.mp4" "$OUT/clip3.mp4" "$OUT/clip4.mp4" "$OUT/clip5.mp4" > "$OUT/list.txt"
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$OUT/list.txt" -c copy "$OUT/Frengki-Jangan-Menyerah.mp4"
mkdir -p "$HOME/storage/downloads" 2>/dev/null || true
cp "$OUT/Frengki-Jangan-Menyerah.mp4" "$HOME/storage/downloads/" 2>/dev/null || true
echo "=== HASIL VIDEO ==="
ls -lh "$OUT/Frengki-Jangan-Menyerah.mp4"

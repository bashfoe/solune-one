#!/bin/bash
# Renders the Blender scenes, then builds
#   blender/mp4/        camera templates, 1920x1080, 24 fps: one per part (S1-S4) plus S5
#   blender/keyframes/  the frames shared by two neighbouring parts, as PNG (start/end images)
#   public/sequences/   website frames, 1280x720, 12 fps, WebP, plus manifest.json
# Usage: blender/render.sh [main s5 s5m]
set -euo pipefail
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
SCENES="${*:-main s5 s5m}"
LIGHT=0xF5F5F7; DARK=0x101012   # must match src/style.css

for s in $SCENES; do rm -rf ".render/$s"; done
"$BLENDER" -b --factory-startup --python-exit-code 1 -P blender/build_scenes.py -- --render $SCENES | grep '@@'
mkdir -p blender/mp4 blender/keyframes

# $1 input pattern, $2 first frame, $3 frame count, $4 output, $5 background filter chain ending in [bg]
mp4() {
  ffmpeg -y -loglevel error -framerate 24 -start_number "$2" -i "$1" -frames:v "$3" \
    -filter_complex "$5;[bg][0:v]overlay=format=auto,format=yuv420p" \
    -c:v libx264 -crf 18 -movflags +faststart "$4"
}
# $1 frame number, $2 background colour, $3 output: one opaque still of the continuous move
still() {
  ffmpeg -y -loglevel error -i "$(printf '.render/main/%04d.png' "$1")" \
    -filter_complex "color=$2:s=1920x1080[bg];[bg][0:v]overlay=format=auto" -frames:v 1 "blender/keyframes/$3"
}
webp() { # $1 scene
  rm -rf "public/sequences/$1"; mkdir -p "public/sequences/$1"
  ffmpeg -y -loglevel error -framerate 24 -i ".render/$1/%04d.png" \
    -vf "select='not(mod(n\,2))',scale=1280:720" -fps_mode vfr -c:v libwebp -quality 78 "public/sequences/$1/%04d.webp"
}

for s in $SCENES; do
  if [ "$s" = main ]; then
    # The move is rendered on a transparent background. Parts share their boundary frame:
    # S1 = frames 1-121, S2 = 121-217, S3 = 217-409, S4 = 409-529.
    in=".render/main/%04d.png"
    mp4 "$in" 1   121 blender/mp4/s1-still.mp4          "color=$LIGHT:s=1920x1080:r=24[bg]"
    mp4 "$in" 121 97  blender/mp4/s2-quarter-orbit.mp4  "color=$LIGHT:s=1920x1080:r=24[bg]"
    # S3: background goes light -> dark between second 1 and 3 of the part
    mp4 "$in" 217 193 blender/mp4/s3-the-turn.mp4 \
      "color=$LIGHT:s=1920x1080:r=24[l];color=$DARK:s=1920x1080:r=24,format=rgba,fade=t=in:st=1:d=2:alpha=1[d];[l][d]overlay=format=auto[bg]"
    mp4 "$in" 409 121 blender/mp4/s4-table.mp4          "color=$DARK:s=1920x1080:r=24[bg]"
    still 1   $LIGHT k0-start.png
    still 121 $LIGHT k1-hero-to-solo.png
    still 217 $LIGHT k2-solo-to-turn.png
    still 409 $DARK  k3-turn-to-room.png
    still 529 $DARK  k4-end.png
    webp main
  else
    # s5 = horizontal (desktop), s5m = vertical (phone, portrait)
    mp4 ".render/$s/%04d.png" 1 144 "blender/mp4/$s-drift-apart.mp4" "color=$LIGHT:s=1920x1080:r=24[bg]"
    webp "$s"
  fi
done
rm -rf public/sequences/s1 public/sequences/s2 public/sequences/s3 public/sequences/s4

# manifest the website player reads; replace files and counts here to swap in real footage
python3 - <<'PY'
import json, os
root = "public/sequences"
m = {s: {"count": len([f for f in os.listdir(f"{root}/{s}") if f.endswith(".webp")]), "width": 1280, "height": 720, "fps": 12}
     for s in sorted(os.listdir(root)) if os.path.isdir(f"{root}/{s}")}
json.dump(m, open(f"{root}/manifest.json", "w"), indent=2)
print(json.dumps(m))
PY

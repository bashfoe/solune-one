#!/bin/bash
# Turns the final Cycles frames (.render/final/, see render_final.sh) into what the website loads:
#   public/sequences/<scene>/NNNN.webp   every frame (24 fps; EVERY=2 for 12 fps), 1920x1080 (W, H), with alpha
#   public/sequences/manifest.json
#   public/reference/final_*.webp        close-ups for the Specs tiles (from build_final.py -- --bento)
# The table shadow (main_shadow) is laid under the product in the same frame, at SHADOW opacity.
# Sets: F=<frame folder> SCENES="main" SUFFIX=-m W= H= EVERY=  e.g. the phone set of the journey:
#   SCENES=main SUFFIX=-m EVERY=2 W=1280 H=720 blender/publish_final.sh
#   and the 4K desktop set: F=.render/final4k EVERY=2 W=3840 H=2160 blender/publish_final.sh
# Usage: blender/publish_final.sh        Q=78 WebP quality, SHADOW=0.55 shadow opacity (0 = none)
set -euo pipefail
cd "$(dirname "$0")/.."
F="${F:-.render/final}"; SEQ=public/sequences; SCENES="${SCENES:-main s5 s5m}"; SUFFIX="${SUFFIX:-}"
SH=.render/final/main_shadow   # the shadow is always the 1080p pass, scaled to the frame
 Q="${Q:-78}"; W="${W:-1920}"; H="${H:-1080}"; SHADOW="${SHADOW:-0.55}"; EVERY="${EVERY:-1}"
ff() { ffmpeg -y -loglevel error "$@"; }
for s in $SCENES; do
  o="$s$SUFFIX"; rm -rf "$SEQ/$o"; mkdir -p "$SEQ/$o"
  k=0
  for f in "$F/$s"/[0-9][0-9][0-9][0-9].png; do
    n=$((10#$(basename "$f" .png))); (( (n - 1) % EVERY )) && continue
    k=$((k + 1)); out=$(printf '%s/%s/%04d.webp' "$SEQ" "$o" "$k")
    sh="$SH/$(basename "$f")"
    if [ "$s" = main ] && [ -f "$sh" ] && [ "$SHADOW" != 0 ]; then
      ff -i "$sh" -i "$f" -filter_complex "[0:v]format=rgba,colorchannelmixer=aa=$SHADOW,scale=$W:$H[s];[1:v]scale=$W:$H:flags=lanczos[p];[s][p]overlay=format=auto" \
        -c:v libwebp -quality "$Q" "$out" &
    else
      ff -i "$f" -vf "scale=$W:$H:flags=lanczos" -c:v libwebp -quality "$Q" "$out" &
    fi
    (( k % 12 )) || wait
  done
  wait
done
mkdir -p public/reference
for n in grille front cushion; do
  [ -f ".render/final/bento/$n.png" ] && cwebp -quiet -q 86 ".render/final/bento/$n.png" -o "public/reference/final_$n.webp"
done
for n in chalk graphite; do   # turntables for the Colours section (build_final.py -- --spin): 72 views each
  d=".render/final/spin/$n"; [ -f "$d/0072.png" ] || continue
  rm -rf "$SEQ/spin-$n"; mkdir -p "$SEQ/spin-$n"
  for f in "$d"/[0-9][0-9][0-9][0-9].png; do ff -i "$f" -c:v libwebp -quality 80 "$SEQ/spin-$n/$(basename "$f" .png).webp" & done; wait
done
for n in chalk graphite; do   # colourways (build_final.py -- --colours), cropped to the product
  [ -f ".render/final/colours/$n.png" ] && ff -i ".render/final/colours/$n.png" -vf "crop=1400:1500:500:150" -c:v libwebp -quality 86 "public/reference/colour_$n.webp"
done
python3 - <<'PY'
import json, os
root = "public/sequences"
m = {s: {"count": len([f for f in os.listdir(f"{root}/{s}") if f.endswith(".webp")])}
     for s in sorted(os.listdir(root)) if os.path.isdir(f"{root}/{s}")}
json.dump(m, open(f"{root}/manifest.json", "w"), indent=2)
print(json.dumps(m))
PY
du -sh "$SEQ" "$SEQ"/*/

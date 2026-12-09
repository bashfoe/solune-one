#!/bin/bash
# Comparison sheets for the test stills: render on the light page colour | on the dark one | reference photo.
# Usage: blender/compare.sh   (after build_final.py -- --test)
set -euo pipefail
cd "$(dirname "$0")/.."
refs=(30_s3_start_photo 31_s3_end_photo_fit 20_hero_front_v2 23_exploded_6parts_v2)
for n in 1 2 3 4; do
  ffmpeg -y -loglevel error -i "docs/screenshots/final_test_$n.png" -i "assets/reference/${refs[$((n-1))]}.png" -filter_complex \
    "[0:v]scale=960:540,split[a][b];color=0xF5F5F7:s=960x540[l];color=0x101012:s=960x540[d];[l][a]overlay=format=auto[x];[d][b]overlay=format=auto[y];[1:v]scale=960:540[r];[x][y][r]hstack=3" \
    -frames:v 1 "docs/screenshots/final_test_${n}_compare.png"
done
# close-ups of the product for judging material detail (not referenced by the page)
crops=(660:560:600:180 640:440:640:340 560:760:680:160 1500:420:210:330)
for n in 1 2 3 4; do
  ffmpeg -y -loglevel error -i "docs/screenshots/final_test_$n.png" -filter_complex \
    "[0:v]crop=${crops[$((n-1))]},split[a][b];[a]pad=iw:ih:0:0:0xF5F5F7[x];color=0xF5F5F7[c1];[b]null[y];[x][y]hstack" -frames:v 1 ".render/final/test/crop_$n.png" 2>/dev/null || true
done

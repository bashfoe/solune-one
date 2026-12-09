#!/bin/bash
# 4K pass for the website (3840x2160, all frames): .render/final4k/<scene>/NNNN.png. Resumable.
# The table shadow stays at 1080p (.render/final/main_shadow), it is soft anyway.
# Usage: caffeinate -dims blender/render_4k.sh        Log: .render/final4k/render.log
set -uo pipefail
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-/Applications/Blender 5.2.app/Contents/MacOS/Blender}"
mkdir -p .render/final4k
"$BLENDER" -b --factory-startup --python-exit-code 1 -P blender/build_final.py -- --render main s5 s5m --every 1 \
  --scale 200 --samples 512 --noise 0.005 --out "$PWD/.render/final4k" 2>&1 | grep --line-buffered -E '@@|Error|Traceback' >> .render/final4k/render.log
echo "@@ done $(date '+%H:%M:%S')" >> .render/final4k/render.log

#!/bin/bash
# Renders the whole final film with Cycles: .render/final/<scene>/NNNN.png (RGBA) and the table shadow
# in .render/final/main_shadow/. Resumable: finished frames are skipped, so just start it again.
# The odd frames (the ones the website uses, 12 fps) come first, then the rest for the 24 fps masters.
# Usage: caffeinate -dims blender/render_final.sh        Log: .render/final/render.log
set -uo pipefail
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-/Applications/Blender 5.2.app/Contents/MacOS/Blender}"
SAMPLES="${SAMPLES:-512}"; NOISE="${NOISE:-0.005}"
mkdir -p .render/final
run() { "$BLENDER" -b --factory-startup --python-exit-code 1 -P blender/build_final.py -- "$@" 2>&1 | grep --line-buffered -E '@@|Error|Traceback' >> .render/final/render.log; }
for every in 2 1; do
  echo "@@ pass every=$every $(date '+%H:%M:%S')" >> .render/final/render.log
  run --render main s5 s5m --every $every --samples "$SAMPLES" --noise "$NOISE"
  run --render main --shadow --every $every --samples 128 --noise 0.02
done
echo "@@ done $(date '+%H:%M:%S')" >> .render/final/render.log

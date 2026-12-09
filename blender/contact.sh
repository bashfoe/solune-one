#!/bin/bash
# Contact sheet of rendered frames, for checking a running render.
# Usage: blender/contact.sh <scene dir under .render/final> <output.png> [step=20] [background=F5F5F7]
set -euo pipefail
cd "$(dirname "$0")/.."
dir=".render/final/$1"; out="$2"; step="${3:-20}"; bg="${4:-F5F5F7}"
tmp=$(mktemp -d); k=0
for f in "$dir"/[0-9][0-9][0-9][0-9].png; do
  n=$((10#$(basename "$f" .png)))
  if (( (n - 1) % step == 0 )); then k=$((k + 1)); cp "$f" "$tmp/$(printf '%04d' "$k").png"; fi
done
rows=$(( (k + 5) / 6 ))
ffmpeg -y -loglevel error -i "$tmp/%04d.png" -filter_complex \
  "[0:v]scale=320:180,tile=6x$rows:color=0x00000000[t];color=0x$bg:s=1920x$((rows * 180))[b];[b][t]overlay=format=auto" -frames:v 1 "$out"
rm -rf "$tmp"; echo "$k frames -> $out"

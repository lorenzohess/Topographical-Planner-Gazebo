#!/bin/bash
# Two recordings side by side in one video (host ffmpeg): LEFT | RIGHT, each scaled to 960 x 540,
# with a 4 px divider. The shorter video holds its last frame until the longer one ends.
#
#   src/lattice_loop_gz/scripts/side_by_side.sh LEFT.mp4 RIGHT.mp4 OUT.mp4
set -eu
L=$1; R=$2; OUT=$3
dur() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
DL=$(dur "$L"); DR=$(dur "$R")
D=$(python3 -c "print(max($DL, $DR))")
PL=$(python3 -c "print(round($D - $DL + 0.04, 2))"); PR=$(python3 -c "print(round($D - $DR + 0.04, 2))")
mkdir -p "$(dirname "$OUT")"
ffmpeg -y -loglevel error -i "$L" -i "$R" -filter_complex \
  "[0:v]scale=960:540,tpad=stop_mode=clone:stop_duration=$PL,pad=964:540:0:0:color=white[a];\
   [1:v]scale=960:540,tpad=stop_mode=clone:stop_duration=$PR[b];[a][b]hstack=inputs=2[v]" \
  -map "[v]" -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p -t "$D" "$OUT"
echo "$OUT: $(dur "$OUT") s"

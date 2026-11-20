#!/bin/bash
# Planned path and gauges on recordings (lattice_loop_gz.overlay in the distrobox container), then
# video_overlay.mp4 with the ffmpeg of the host.
#
#   src/lattice_loop_gz/scripts/overlay_host.sh REC_DIR [REC_DIR ...]
set -u
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
ARGS=$(printf ' %q' "$@")
env -i HOME="$HOME" USER="$USER" LOGNAME="$USER" SHELL=/bin/bash TERM="${TERM:-xterm}" LANG="${LANG:-C.UTF-8}" \
    PATH="$HOME/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
    distrobox enter "${CONTAINER:-jazzy}" -- bash -c \
    "cd $ROOT && source /opt/ros/jazzy/setup.bash && source install/setup.bash && python3 -m lattice_loop_gz.overlay$ARGS"
for d in "$@"; do
  [ -d "$d/frames_overlay" ] || continue
  ffmpeg -y -loglevel error -framerate 25 -i "$d/frames_overlay/%06d.jpg" -c:v libx264 -preset veryfast -crf 21 \
      -pix_fmt yuv420p "$d/video_overlay.mp4" && echo "video: $d/video_overlay.mp4"
done

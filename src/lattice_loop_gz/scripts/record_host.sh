#!/bin/bash
# Video of a run, for a computer where ROS and Gazebo are in a distrobox container and ffmpeg is on
# the host: operates `python3 -m lattice_loop_gz.record RUN_DIR ...` in the container, then encodes
# its frames to results/recordings/<name>/video.mp4 (H.264, 25 frames each second of sim time).
#
#   src/lattice_loop_gz/scripts/record_host.sh RUN_DIR [arguments of lattice_loop_gz.record]
#   e.g. record_host.sh results/sweeps/l7_random/runs/desktop_rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30
#
# CONTAINER: the distrobox container (default jazzy).
set -u
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
RUN=$1; shift
NAME=""
SSP=""
for ((i = 1; i <= $#; i++)); do
  [ "${!i}" = "--name" ] && j=$((i + 1)) && NAME=${!j}
  [ "${!i}" = "--ssp" ] && SSP=1
done
[ -n "$NAME" ] || [ -z "$SSP" ] || { echo "record_host.sh: with --ssp, give --name" >&2; exit 2; }
[ -n "$NAME" ] || { b=$(basename "$RUN"); NAME=desktop_rec_${b#desktop_}; }
OUT=$ROOT/results/recordings/$NAME
ARGS=$(printf ' %q' "$RUN" "$@")    # quoted: --ssp takes JSON
CMD="cd $ROOT && source /opt/ros/jazzy/setup.bash && source install/setup.bash && python3 -m lattice_loop_gz.record$ARGS"
# a clean environment: the host's ROS (e.g. Humble) must not leak into the container
env -i HOME="$HOME" USER="$USER" LOGNAME="$USER" SHELL=/bin/bash TERM="${TERM:-xterm}" LANG="${LANG:-C.UTF-8}" \
    PATH="$HOME/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
    DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-}" XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-}" \
    DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-}" \
    distrobox enter "${CONTAINER:-jazzy}" -- bash -c "$CMD"
if [ -d "$OUT/frames" ] && [ ! -e "$OUT/video.mp4" ]; then
  ffmpeg -y -loglevel error -framerate 25 -i "$OUT/frames/%06d.jpg" -c:v libx264 -preset veryfast -crf 21 \
      -pix_fmt yuv420p "$OUT/video.mp4"
  echo "video: $OUT/video.mp4 ($(ls "$OUT/frames" | wc -l) frames)"
fi

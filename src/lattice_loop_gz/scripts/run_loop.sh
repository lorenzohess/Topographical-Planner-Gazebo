#!/bin/bash
# One lock-stepped Gazebo run, then its metrics and plot.
#
#   src/lattice_loop_gz/scripts/run_loop.sh NAME SCENARIO MU ROCKS [launch args ...]
#   e.g. run_loop.sh swne_rocks_mu07 terrain_0100_sw_ne 0.7 true
#
# Output: results/runs/NAME/ (run.npz, summary.json, metrics.json, run.png, bag/, gzlog/, launch.log).
# Each run gets its own ROS domain and Gazebo partition, so runs cannot hear each other.
set -u
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
source /opt/ros/jazzy/setup.bash
source "$ROOT/install/setup.bash"
NAME=$1; SC=$2; MU=$3; ROCKS=$4; shift 4
D=$ROOT/results/runs/$NAME
DOMAIN=$(( 40 + $(printf '%s' "$NAME" | cksum | cut -d' ' -f1) % 150 ))
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=$DOMAIN GZ_PARTITION=loop_$NAME
rm -rf "$D"; mkdir -p "$D"
T0=$(date +%s)
timeout 5400 ros2 launch lattice_loop_gz gz_loop.launch.py scenario:=$SC mu:=$MU rocks:=$ROCKS run_dir:=$D "$@" \
    > "$D/launch.log" 2>&1
echo "wall time $(( $(date +%s) - T0 )) s" >> "$D/launch.log"
cd "$ROOT/src/lattice_loop" && python3 -m lattice_loop.analyze "$D" | tail -1

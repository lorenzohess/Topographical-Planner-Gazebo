#!/bin/bash
# One Gazebo run (step_mode:=lockstep unless given), then its metrics and plot.
#
#   src/lattice_loop_gz/scripts/run_loop.sh NAME SCENARIO MU ROCKS [launch args ...]
#   e.g. run_loop.sh swne_rocks_mu07 terrain_0100_sw_ne 0.7 true
#
# Output: results/runs/NAME/ (run.npz, summary.json, metrics.json, run.png, bag/, gzlog/, launch.log).
# Each run gets its own ROS domain and Gazebo partition, so runs cannot hear each other.
# Gazebo discovery stays on loopback (GZ_IP 127.0.0.1, unless the shell sets GZ_IP): on some
# networks the Gazebo processes do not find each other at the WLAN address.
# The launch stops after 300 s of wall time: a run that takes longer needs optimization.
# Environment (for the sweep runner, lattice_loop_gz.sweep):
#   RUNS_DIR       folder of the run folders (default results/runs)
#   WALL_TIMEOUT   wall-time limit of the launch [s] (default 300)
#   RUN_DOMAIN     ROS domain of the run (default: from a checksum of NAME, 40..189). Parallel runs
#                  must have different domains; the checksum can give two names the same one.
#   NO_PLOT=1      metrics.json only, no run.png

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
source /opt/ros/jazzy/setup.bash
source "$ROOT/install/setup.bash"
NAME=$1; SC=$2; MU=$3; ROCKS=$4; shift 4
D=${RUNS_DIR:-$ROOT/results/runs}/$NAME
DOMAIN=${RUN_DOMAIN:-$(( 40 + $(printf '%s' "$NAME" | cksum | cut -d' ' -f1) % 150 ))}
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=$DOMAIN GZ_PARTITION=loop_$NAME
export GZ_IP="${GZ_IP:-127.0.0.1}"
rm -rf "$D"; mkdir -p "$D"
T0=$(date +%s)
# timeout puts itself and the launch in a new process group, so a SIGINT or SIGTERM to this script's
# group (Ctrl+C of a sweep, Sweep.stop) does not get to the launch. Send it on to timeout, which
# sends it to the launch.
timeout -k 30 "${WALL_TIMEOUT:-300}" ros2 launch lattice_loop_gz gz_loop.launch.py scenario:=$SC mu:=$MU rocks:=$ROCKS run_dir:=$D "$@" \
    > "$D/launch.log" 2>&1 &
TPID=$!
trap 'kill -INT $TPID 2>/dev/null' INT
trap 'kill -TERM $TPID 2>/dev/null' TERM
while kill -0 $TPID 2>/dev/null; do wait $TPID; done
trap - INT TERM
echo "wall time $(( $(date +%s) - T0 )) s" >> "$D/launch.log"
cd "$ROOT/src/lattice_loop" && python3 -m lattice_loop.analyze "$D" ${NO_PLOT:+--no-plot} | tail -1

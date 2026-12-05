#!/bin/bash
# The demo: one lock-stepped Gazebo run with the Gazebo window. The vehicle drives from the start to the
# goal of the route. The settings are those of the final sweeps (results/report_2026-12-04/RESULTS.md):
# mu 0.7, rocks, tilt check on, lambda 1, lambda_t 1, 10 km/h, window 30 m, 5000 expansions.
#
#   docker/demo.sh                          # in the container (the CMD of the Dockerfile) or in the workspace
#   SCENARIO=level7_c100_sw_ne docker/demo.sh
#
# Environment:
#   SCENARIO   route (default level7_c100_nw_se: Level7 crop of 100 m x 100 m, from the northwest
#              corner to a goal between the rocks of the southeast corner, about 125 m). The world of its dataset is made
#              at the start if it is not in worlds/ (make_worlds.sh, about 1 min).
#   HEADLESS=1 no Gazebo window (a test without a display). The run is the same: lock-step does not
#              depend on the window.
# Output: results/runs/demo_<SCENARIO>/ (run.png, summary.json, metrics.json, launch.log).
set -e
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
source install/setup.bash
export GZ_IP="${GZ_IP:-127.0.0.1}"
SC=${SCENARIO:-level7_c100_nw_se}
GUI=true
[ "${HEADLESS:-0}" = 1 ] && GUI=false

DATASET=$(python3 -c "import sys, tomllib; from lattice_loop.maps import scenario_path; \
print(tomllib.load(open(scenario_path(sys.argv[1]), 'rb'))['map']['dataset'])" "$SC")
if [ ! -d "worlds/${DATASET}_mu07" ]; then
    echo "making the world of $DATASET (about 1 min)"
    DATASET=$DATASET src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
fi

O='{"planner.max_expansions": 5000, "tilt.enabled": true, "costfield.geometric_check": true,
    "costfield.dynamic_check": true, "costfield.risk_lambda": 1.0, "tilt.risk_lambda": 1.0,
    "vehicle.speed_kmh": 10}'
# With the window: the camera of the Gazebo window follows the vehicle and looks at it (topic /gui/track
# of the CameraTracking plugin of the window). run_loop.sh puts Gazebo in the partition loop_<run name>.
follow_vehicle() {
    export GZ_PARTITION=loop_demo_$SC
    until gz topic -l 2>/dev/null | grep -qx /gui/track; do sleep 1; done
    for _ in 1 2 3; do
        gz topic -t /gui/track -m gz.msgs.CameraTrack -p 'track_mode: FOLLOW_LOOK_AT,
            follow_target: {name: "mrzr_d4"}, track_target: {name: "mrzr_d4"},
            follow_offset: {x: -9, y: 0, z: 4}, follow_pgain: 0.5, track_pgain: 0.5' 2>/dev/null
        sleep 2
    done
}
FPID=
if [ "$GUI" = true ]; then follow_vehicle & FPID=$!; fi

echo "demo: $SC, Gazebo window $GUI. The run ends at the goal or after 300 s of sim time."
WALL_TIMEOUT=${WALL_TIMEOUT:-1200} src/lattice_loop_gz/scripts/run_loop.sh "demo_$SC" "$SC" 0.7 true \
    window_m:=30 bag:=false gzlog:=false gui:=$GUI ssp_overrides:="$O" > /dev/null || true
[ -n "$FPID" ] && kill $FPID 2>/dev/null || true

python3 - "results/runs/demo_$SC" <<'EOF'
import json, sys
d = sys.argv[1]
s = json.load(open(f'{d}/summary.json'))
try:
    m = json.load(open(f'{d}/metrics.json'))
    print(f"outcome: {s['outcome']}, driven {m['driven_m']:.1f} m, {m['sim_time_s']:.1f} s of sim time")
except (OSError, KeyError):
    print(f"outcome: {s['outcome']}")
print(f"plot of the run: {d}/run.png, log: {d}/launch.log")
sys.exit(0 if s['outcome'] == 'goal' else 1)
EOF

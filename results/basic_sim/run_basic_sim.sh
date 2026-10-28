#!/bin/bash
# Basic sim (ssp run) on the loop's settings, per scenario, friction and window.
# Run from the repo root after sourcing ROS (system Python 3.12). Output: results/basic_sim/*.json
#   run_basic_sim.sh            rho read at the rear-axle centre (ssp's default), windows 20 and 10 m
#   run_basic_sim.sh lead       rho read at the leading edge (front 2.36 m forward, rear 0.32 m in reverse), 20 m
#   run_basic_sim.sh leadyaw    the same, with the PRMM heading index = yaw (costfield.prmm_heading = ccw_from_x)
#   run_basic_sim.sh yaw        rear-axle centre, PRMM heading index = yaw, 20 m
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
SSP=$ROOT/vendor/basic-simulation-planner
export PYTHONPATH=$SSP:$ROOT/vendor/prmmlib/src:${NAV2_DIR:-/home/user/ext/navigation2}:${PYTHONPATH:-}
OUT=${OUT:-$ROOT/results/basic_sim}
LEAD=()
WINDOWS="20 10"
SUFFIX=""
case "${1:-}" in
  lead|leadyaw) LEAD=(--set costfield.rho_point_front_m=2.36 --set costfield.rho_point_rear_m=0.32)
                WINDOWS=20; SUFFIX=_$1 ;;
  yaw) WINDOWS=20; SUFFIX=_yaw ;;
esac
case "${1:-}" in
  leadyaw|yaw) LEAD+=(--set 'costfield.prmm_heading="ccw_from_x"') ;;
esac
cd "$SSP"
for sc in terrain_0100_sw_ne terrain_0100_nw_se; do
  for mu in 0.7 0.5 0.3; do
    for win in $WINDOWS; do
      tag=${sc}_mu${mu}_w${win}${SUFFIX}
      python3 -m ssp run $sc \
        --set 'costfield.map_source="heading"' --set planner.allow_reverse=true \
        --set planner.window_m=$win --set 'costfield.geometric_model="steady_state"' \
        --set costfield.dynamic_check=true \
        --set scenario.friction.default_mu=$mu --set lattice.design_mu=$mu "${LEAD[@]}" \
        > "$OUT/$tag.log" 2>&1
      run=$(sed -n 's/^-> //p' "$OUT/$tag.log")
      [ -n "$run" ] && cp "$SSP/$run/metrics.json" "$OUT/$tag.metrics.json" && cp "$SSP/$run/record.json" "${RECORD_DIR:-/tmp}/basic_sim_$tag.record.json"
      echo "$tag: $(grep -m1 '"outcome"' "$OUT/$tag.log")"
    done
  done
done

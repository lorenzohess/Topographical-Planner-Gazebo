#!/bin/bash
# Basic sim (ssp run) on the loop's settings, per scenario, friction and window.
# Run from the repo root after sourcing ROS (system Python 3.12). Output: results/basic_sim/*.json
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
SSP=$ROOT/vendor/basic-simulation-planner
export PYTHONPATH=$SSP:$ROOT/vendor/prmmlib/src:${NAV2_DIR:-/home/user/ext/navigation2}:${PYTHONPATH:-}
OUT=$ROOT/results/basic_sim
cd "$SSP"
for sc in terrain_0100_sw_ne terrain_0100_nw_se; do
  for mu in 0.7 0.5 0.3; do
    for win in 20 10; do
      tag=${sc}_mu${mu}_w${win}
      python3 -m ssp run $sc \
        --set 'costfield.map_source="heading"' --set planner.allow_reverse=true \
        --set planner.window_m=$win --set 'costfield.geometric_model="steady_state"' \
        --set costfield.dynamic_check=true \
        --set scenario.friction.default_mu=$mu --set lattice.design_mu=$mu \
        > "$OUT/$tag.log" 2>&1
      run=$(sed -n 's/^-> //p' "$OUT/$tag.log")
      [ -n "$run" ] && cp "$SSP/$run/metrics.json" "$OUT/$tag.metrics.json" && cp "$SSP/$run/record.json" "/home/user/ext/basic_sim_$tag.record.json"
      echo "$tag: $(grep -m1 '"outcome"' "$OUT/$tag.log")"
    done
  done
done

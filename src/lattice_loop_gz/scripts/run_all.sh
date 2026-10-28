#!/bin/bash
# Stage 4: every lock-stepped run, one after another (planning times are wall clock, so runs do
# not share the CPU). No rocks first, then rocks; mu 0.7, 0.5, 0.3; both scenarios; then two
# comparisons on SW->NE without rocks at mu 0.7: the plugin's default steering gain, and snapped
# search starts.
#
#   src/lattice_loop_gz/scripts/run_all.sh [NAME_FILTER]      (e.g. run_all.sh rocks_mu07)
HERE=$(cd "$(dirname "$0")" && pwd)
RUNS="
swne_norocks_mu07 terrain_0100_sw_ne 0.7 false
nwse_norocks_mu07 terrain_0100_nw_se 0.7 false
swne_norocks_mu05 terrain_0100_sw_ne 0.5 false
nwse_norocks_mu05 terrain_0100_nw_se 0.5 false
swne_norocks_mu03 terrain_0100_sw_ne 0.3 false
nwse_norocks_mu03 terrain_0100_nw_se 0.3 false
swne_rocks_mu07 terrain_0100_sw_ne 0.7 true
nwse_rocks_mu07 terrain_0100_nw_se 0.7 true
swne_rocks_mu05 terrain_0100_sw_ne 0.5 true
nwse_rocks_mu05 terrain_0100_nw_se 0.5 true
swne_rocks_mu03 terrain_0100_sw_ne 0.3 true
nwse_rocks_mu03 terrain_0100_nw_se 0.3 true
swne_norocks_mu07_steergain1 terrain_0100_sw_ne 0.7 false steer_p_gain:=1.0
swne_norocks_mu07_snapped terrain_0100_sw_ne 0.7 false start_mode:=snapped
"
echo "$RUNS" | while read -r name sc mu rocks extra; do
  [ -z "$name" ] && continue
  [ -n "$1" ] && [[ "$name" != *"$1"* ]] && continue
  echo "== $name $(date +%H:%M:%S)"
  "$HERE/run_loop.sh" "$name" "$sc" "$mu" "$rocks" max_sim_time_s:=240.0 $extra
done

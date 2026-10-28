#!/bin/bash
# Stage 4: the lock-stepped runs, one after another (planning times are wall clock, so runs do
# not share the CPU). Breadth first: no rocks briefly, then rocks; mu 0.7, 0.5, 0.3; both scenarios.
#
#   src/lattice_loop_gz/scripts/run_matrix.sh [extra launch args ...]
HERE=$(cd "$(dirname "$0")" && pwd)
RUNS="
swne_norocks_mu07 terrain_0100_sw_ne 0.7 false
nwse_norocks_mu07 terrain_0100_nw_se 0.7 false
swne_rocks_mu07 terrain_0100_sw_ne 0.7 true
nwse_rocks_mu07 terrain_0100_nw_se 0.7 true
swne_rocks_mu05 terrain_0100_sw_ne 0.5 true
nwse_rocks_mu05 terrain_0100_nw_se 0.5 true
swne_rocks_mu03 terrain_0100_sw_ne 0.3 true
nwse_rocks_mu03 terrain_0100_nw_se 0.3 true
"
echo "$RUNS" | while read -r name sc mu rocks; do
  [ -z "$name" ] && continue
  echo "== $name $(date +%H:%M:%S)"
  "$HERE/run_loop.sh" "$name" "$sc" "$mu" "$rocks" "$@"
done

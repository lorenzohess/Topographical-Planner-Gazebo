#!/bin/bash
# Build the Gazebo worlds for the loop runs with stateLattice's terrain_to_world:
# terrain_0100 with and without rocks, at each ground friction mu. One mu feeds both Gazebo
# (--friction here) and the planner (friction.default_mu, lattice.design_mu).
#
#   src/lattice_loop_gz/scripts/make_worlds.sh [OUT_DIR] [MU ...]     (after sourcing the workspace)
#
# Default OUT_DIR: <repo>/worlds (gitignored; terrain.obj alone is ~200 MB per world).
# World names: terrain_0100_mu07, terrain_0100_norocks_mu07, ... (mu 0.7 -> "07").
set -e
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
OUT=${1:-$ROOT/worlds}
shift || true
MUS=${*:-0.7 0.5 0.3}
TERRAIN=$ROOT/vendor/terrain/terrain_0100
PRMM=$ROOT/vendor/prmm/terrain_0100
for mu in $MUS; do
  tag=$(printf '%s' "$mu" | tr -d '.')
  ros2 run stateLattice terrain_to_world "$TERRAIN" --prmm "$PRMM" --output "$OUT" \
      --friction "$mu" --name "terrain_0100_mu$tag"
  ros2 run stateLattice terrain_to_world "$TERRAIN" --prmm "$PRMM" --output "$OUT" \
      --friction "$mu" --no-rocks --name "terrain_0100_norocks_mu$tag"
done

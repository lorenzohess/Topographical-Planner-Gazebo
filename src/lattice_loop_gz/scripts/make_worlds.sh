#!/bin/bash
# Build the Gazebo worlds for the loop runs with stateLattice's terrain_to_world:
# terrain_0100 with and without rocks, at each ground friction mu. One mu feeds both Gazebo
# (--friction here) and the planner (friction.default_mu, lattice.design_mu).
#
#   src/lattice_loop_gz/scripts/make_worlds.sh [OUT_DIR] [MU ...]     (after sourcing the workspace)
#
# Default OUT_DIR: <repo>/worlds (gitignored). World names: terrain_0100_mu07,
# terrain_0100_norocks_mu07, ... (mu 0.7 -> "07"). Fewer frictions, fewer worlds:
#   make_worlds.sh "" 0.7          # only mu 0.7 (two worlds, ~420 MB)
# The worlds of one terrain differ only in their friction (the .sdf and metadata.json); their
# mesh, textures and grids are hard-linked to the first world's, so each extra mu costs ~1 MB
# instead of ~210 MB (terrain.obj alone is ~200 MB).
set -e
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
OUT=${1:-$ROOT/worlds}
[ -z "$OUT" ] && OUT=$ROOT/worlds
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

# Hard-link identical heavy files across the mu variants of each terrain.
for kind in terrain_0100 terrain_0100_norocks; do
  first=""
  for mu in $MUS; do
    d="$OUT/${kind}_mu$(printf '%s' "$mu" | tr -d '.')"
    [ -d "$d" ] || continue
    if [ -z "$first" ]; then first=$d; continue; fi
    for f in terrain.obj terrain_color.png heightmap.png heights.npy slope.npy preview.png; do
      [ -f "$first/$f" ] && [ -f "$d/$f" ] && cmp -s "$first/$f" "$d/$f" && ln -f "$first/$f" "$d/$f"
    done
  done
done
du -sh "$OUT"

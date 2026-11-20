#!/bin/bash
# Build the Gazebo worlds for the loop runs with stateLattice's terrain_to_world: one terrain with
# and without rocks, at each ground friction mu. One mu feeds both Gazebo (--friction here) and the
# planner (friction.default_mu, lattice.design_mu).
#
#   src/lattice_loop_gz/scripts/make_worlds.sh [OUT_DIR] [MU ...]     (after sourcing the workspace)
#   DATASET=level7_c400 src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
#
# DATASET (default terrain_0100): the PRMM dataset of the scenarios. The terrain is
# <data root>/terrain/<DATASET>_gz if it exists (a coarser grid for Gazebo), else
# <data root>/terrain/<DATASET>; the data roots are those of lattice_loop.maps (vendor/,
# level7_crops_2026-11-12/, maps/*/).
# VISUAL (default auto): 1 = terrain_to_world (collision heightmap and a visual mesh), 0 =
# lattice_loop_gz.collision_world (collision heightmap only, no mesh, no padding; for the 1 km maps,
# where the mesh would be ~20 GB). auto = 0 for a terrain grid larger than 4097 pixels.
#   DATASET=level7_full src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7 0.5 0.3
# Default OUT_DIR: <repo>/worlds (gitignored). World names: <DATASET>_mu07,
# <DATASET>_norocks_mu07, ... (mu 0.7 -> "07"). Fewer frictions, fewer worlds:
#   make_worlds.sh "" 0.7          # only mu 0.7 (two worlds, ~420 MB for terrain_0100)
# The worlds of one terrain differ only in their friction (the .sdf and metadata.json); their
# mesh, textures and grids are hard-linked to the first world's, so each extra mu costs ~1 MB
# instead of ~210 MB (terrain.obj alone is ~200 MB).
set -e
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
OUT=${1:-$ROOT/worlds}
[ -z "$OUT" ] && OUT=$ROOT/worlds
shift || true
MUS=${*:-0.7 0.5 0.3}
DATASET=${DATASET:-terrain_0100}
read -r TERRAIN PRMM < <(python3 -c "from lattice_loop.maps import gz_terrain_dir, prmm_dir, gz_prmm_dir; \
print(gz_terrain_dir('$DATASET'), gz_prmm_dir('$DATASET'))")
echo "terrain $TERRAIN, preview PRMM $PRMM"
VISUAL=${VISUAL:-auto}
if [ "$VISUAL" = auto ]; then
  VISUAL=$(python3 -c "import numpy as np; print(int(np.load('$TERRAIN/heightmap.npy', mmap_mode='r').shape[0] <= 4097))")
fi
for mu in $MUS; do
  tag=$(printf '%s' "$mu" | tr -d '.')
  if [ "$VISUAL" = 0 ]; then
    python3 -m lattice_loop_gz.collision_world "$TERRAIN" --output "$OUT" --friction "$mu" --name "${DATASET}_mu$tag"
    python3 -m lattice_loop_gz.collision_world "$TERRAIN" --output "$OUT" --friction "$mu" --no-rocks \
        --name "${DATASET}_norocks_mu$tag"
    continue
  fi
  ros2 run stateLattice terrain_to_world "$TERRAIN" --prmm "$PRMM" --output "$OUT" \
      --friction "$mu" --name "${DATASET}_mu$tag"
  ros2 run stateLattice terrain_to_world "$TERRAIN" --prmm "$PRMM" --output "$OUT" \
      --friction "$mu" --no-rocks --name "${DATASET}_norocks_mu$tag"
done

# Hard-link identical heavy files across the mu variants of each terrain.
for kind in "$DATASET" "${DATASET}_norocks"; do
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

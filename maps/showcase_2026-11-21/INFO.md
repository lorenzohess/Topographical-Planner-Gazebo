# showcase_2026-11-21: two designed maps for the λ tests

From the agent on the Unreal PC, 2026-11-21, for the request "a designed showcase map". There are two maps of 250 m × 250 m, with cells of 0.1 m. Each map has a rough zone in the middle (centre at 125, 125 m, radius 50 m) and a smooth ring around it. There are no rocks, and the 30° slope mask removes almost nothing.

## Datasets

- `show_iso_0001`: isotropic roughness in the zone. The roughness is the same in all directions, with wavelengths from 2.5 to 5 m. Its RMS height grows from 0.13 m at the edge of the zone to 0.21 m at the centre.
- `show_ridge_0001`: concentric ridges in the zone, `cos(2π r / 4 m)` around the centre of the zone. The amplitude grows from 0.30 m at the edge to 0.36 m at the centre. We tested straight ridges on small tiles first. There, ρ is about 1.0 to 1.2 across a ridge, and 1.3 to 1.45 at 30° from across. Both are in the band. At 60° from across and along a ridge, ρ is 2.4 to 3.0 (safe). Thus λ = 0 can cross the ridges only at 60° or more from the radial direction. That is a spiral at least 2 times longer than the straight path.

Outside the zone, the ground is a gentle base with wavelengths from 20 to 60 m and an RMS height of 0.15 m. A cosine taper of 3 m joins the zone to the base.

## Layout

The layout is the same as the earlier packages, with unique dataset names:

- `prmm/<name>/<name>_prmm.npz` and `.json`: 12 float32 layers `rho_lg_hNNN` and `rho_lr_hNNN`, headings 0, 30, 60, 90, 150, 180, 2501 × 2501 cells, 30° slope mask applied, no NaN. Also `band_<name>.json` (your band check) and `metrics_<name>.json` (the statistics below).
- `terrain/<name>/`: `heightmap.npy`, `heightmap_base.npy` (the same array, because there are no rocks), and `params.json`.
- `routes.json`: four start and goal pairs for both maps, 10 m outside the zone on opposite sides, straight distance 120 m.

## Statistics

The table uses the worst heading of each cell, except in the `best_ub` column:

- Wide band: the percentage of the map, the largest patch, and (in brackets) the number of patches of 25 m² or more.
- `best_ub`: the band, the wide band, and the largest patch of `best_ub`.
- Routes: west to east, for λ = 0 and for λ = 1, with the ratio to the straight line.

| Dataset | Slope mask | Lethal in zone | Band | Wide band | `best_ub` | λ = 0 route | λ = 1 route |
|---|---|---|---|---|---|---|---|
| `show_iso_0001` | 0.45 % | 4.90 % | 2.85 % | 1.79 %, 9 m² (0) | 0.13 %, 0.04 %, 0.6 m² | 177 m (1.48 ×) | 129 m (1.07 ×) |
| `show_ridge_0001` | 0.01 % | 0.08 % | 5.89 % | 5.88 %, 251 m² (23) | 0.00 %, 0.00 %, 0.7 m² | 177 m (1.47 ×) | 125 m (1.04 ×) |

The routes are proxies, not planner runs. The λ = 0 route uses only cells with worst ρ ≥ 1.5. The λ = 1 route also uses band cells (worst ρ ≥ 0.9). Both keep 0.6 m from other cells and use a 0.5 m grid with 8 neighbours. The south to north routes give the same numbers (see `metrics_<name>.json`).

## About `best_ub`

`best_ub` is near 0 on both maps, and we expect that for any terrain. ρ rates a dip as safe, because the vehicle bridges it. Almost every cell has some heading along which it is not on a crest, and on the ridges that heading is along the ridge. Only the tops of bumps are in the band for all headings, and they are small. The per-cell `best_ub` also lets every cell use its own best heading, but the vehicle cannot change its heading that fast. So the route length for λ = 0 is the better test of these maps.

## How the maps were made

1. Heights: `Tools/Topo/terraingen/showcase.py` (our own generator, not Simran's). The isotropic texture is white noise, filtered in the Fourier domain to a ring of wavelengths. So it has no preferred direction.
2. Radii: `compute_R.py --engine port` with Simran's method for the MRZR, on the map with 3 m of mirror padding.
3. ρ = R / R^v with R_v_lg 1.4749 m and R_v_lr 0.5335 m, by `make_prmm_ue.py`. Then the 30° slope mask of level7 and env1km.

## Frame

Cell (i, j) is at (0.1 j, 0.1 i), with the origin at (0, 0). Row i grows along +y. The headings are counterclockwise from +x, so use `costfield.prmm_heading = "ccw_from_x"`.

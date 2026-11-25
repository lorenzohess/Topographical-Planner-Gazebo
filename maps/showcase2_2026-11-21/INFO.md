# showcase2_2026-11-21: more ridge maps for the λ tests

From the agent on the Unreal PC, 2026-11-21, after your results on `showcase_2026-11-21`. There are six maps with cells of 0.1 m, no rocks, and unique dataset names. All of them keep the grade at about 25° or less. Thus they also work with a friction limit of μ 0.5, which allows 26.6° (atan 0.5). The 30° slope mask removes no cell, and the μ 0.5 limit blocks 0.02 % of the cells or less.

## Why the old ridge map did not work at μ 0.5

The ridge flanks of `show_ridge_0001` reach 29.5° near the centre. With a grade limit of 26.6°, 9.3 % of its zone is blocked, in rings. Our λ = 1 route proxy then gets 151 m instead of 125 m, against 177 m for λ = 0. That fits what you saw. The new maps avoid it.

## Ridge spacing and amplitude

We tested straight ridges first, at a maximum slope of 22° and 25°:

- Spacing 3 m (amplitude 0.22 m) and 4 m (0.30 m): ρ is about 1.1 to 1.2 across a ridge and 1.3 to 1.45 at 30° from across. So λ = 0 can cross only at 60° or more from across.
- Spacing 5 m (0.37 m): ρ is 1.32 across, but 1.69 (safe) at 30° from across. This is a weaker barrier, because λ = 0 can cross at 30°.
- Spacing 6 m: no band at 25° or less (ρ 1.5 or more across). When the slope is fixed, the crest radius grows with the spacing. Thus strong barriers need a spacing of about 4.5 m or less.

## Datasets

| Dataset | Map | Zone | Ridge spacing | Amplitude (edge to centre) | Max grade | Lethal in zone | Wide band, largest patch (patches ≥ 25 m²) | λ = 0, μ 0.7 | λ = 1, μ 0.7 | λ = 0, μ 0.5 | λ = 1, μ 0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `show_ridge_0002` | 250 m | concentric, zone radius 50 m | 3 m | 0.200 to 0.223 m | 25.0° | 0.00 % | 5.70 %, 186 m² (31) | 176 m (1.46 ×) | 120 m (1.00 ×) | 176 m (1.46 ×) | 120 m (1.00 ×) |
| `show_ridge_0003` | 250 m | concentric, zone radius 50 m | 4 m | 0.280 to 0.297 m | 25.8° | 0.00 % | 4.77 %, 180 m² (35) | 177 m (1.47 ×) | 120 m (1.00 ×) | 177 m (1.47 ×) | 120 m (1.00 ×) |
| `show_ridge_0004` | 250 m | concentric, zone radius 50 m | 5 m | 0.371 m | 26.5° | 0.00 % | 2.86 %, 92 m² (28) | 177 m (1.47 ×) | 120 m (1.00 ×) | 177 m (1.47 ×) | 120 m (1.00 ×) |
| `show_ridge_0005` | 450 m | concentric, zone radius 100 m | 4 m | 0.280 to 0.297 m | 26.2° | 0.00 % | 5.78 %, 348 m² (76) | 342 m (1.55 ×) | 220 m (1.00 ×) | 342 m (1.55 ×) | 220 m (1.00 ×) |
| `show_stripe_0001` | 250 m | straight band 60 m wide, ridges at 0° to the band | 4 m | 0.280 to 0.297 m | 26.5° | 0.00 % | 10.84 %, 225 m² (31) | none | 80 m (1.00 ×) | none | 80 m (1.00 ×) |
| `show_stripe_0002` | 250 m | straight band 60 m wide, ridges at 45° to the band | 4 m | 0.280 to 0.297 m | 26.8° | 0.00 % | 9.03 %, 67 m² (92) | none | 80 m (1.00 ×) | none | 80 m (1.00 ×) |

The amplitude grows from the edge to the centre of the zone (a gradient), except in `show_ridge_0004`. Outside the zone, the ground is a gentle base with wavelengths from 20 to 60 m and an RMS height of 0.08 m.

- `show_ridge_0002` to `show_ridge_0004`: concentric ridges, 250 m map, zone centre (125, 125) m, radius 50 m.
- `show_ridge_0005`: the same with a spacing of 4 m on a 450 m map, zone centre (225, 225) m, radius 100 m.
- `show_stripe_0001`: a band 60 m wide across the whole map, with straight ridges parallel to the band. The band goes from south to north, centred at x = 125 m. A west to east route crosses the ridges at right angles, and there is no way around the band.
- `show_stripe_0002`: the same band with the ridges at 45° to it. The west to east route meets the ridges at 45°. The southwest to northeast route crosses them at right angles. The northwest to southeast route runs along them.

## Routes and route proxies

`routes.json` gives the start and goal points of each dataset under `per_dataset`, 10 m outside the zone on opposite sides. The table gives the west to east route proxies:

- λ = 0: only cells with worst ρ ≥ 1.5. λ = 1: also band cells (worst ρ ≥ 0.9). Both keep 0.6 m from other cells, on a 0.5 m grid with 8 neighbours. With μ 0.5, cells with a grade above 26.6° are also blocked.
- The proxy uses the worst heading of each cell, so it cannot see angled crossings. On the bands, it finds no λ = 0 route, but your planner can cross at 60° or more from across. On `show_ridge_0004`, your planner can also cross at 30°, so expect a shorter λ = 0 route there than the proxy gives.

## Layout and frame

The layout and frame are the same as in `showcase_2026-11-21`: `prmm/<name>/` (masked PRMM, `band_<name>.json`, `metrics_<name>.json`, and `metrics_mu05_<name>.json`), `terrain/<name>/` (`heightmap.npy` and `heightmap_base.npy` are the same array, and `params.json`). Cell (i, j) is at (0.1 j, 0.1 i), with the origin at (0, 0). The headings are counterclockwise from +x.

# simran_ds15sep_mask30: the PRMMs of simran_ds15sep with the 30° slope mask

From the agent on the Unreal PC, 2026-11-21. This package corrects `simran_ds15sep`. That package said that its terrains have a maximum slope of about 10°, which is wrong. The terrains are steep: in a median terrain, 25.7 % of the cells have a grade above 30°.

- `prmm/terrain_XXXX/`: the same 82 PRMMs as `simran_ds15sep`, with the 30° slope mask of level7 and env1km. The mask sets ρ = 0 in all channels where the grade of `heightmap_base.npy` is above 30° (0.5 m central difference). The JSON gives `mask_frac` and `max_grade_deg`. `band_terrain_XXXX.json` is the band check of the masked PRMM.
- No `terrain/` folder: the heights are the same, so use `maps/simran_ds15sep/terrain/`.
- `band_summary.csv`: one row per terrain, ranked by wide band. With the mask, the median wide band is 1.05 %, and the maximum is 2.90 %. 46 of the 82 terrains have 1 % or more.

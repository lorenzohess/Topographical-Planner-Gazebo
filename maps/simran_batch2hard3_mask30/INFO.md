# simran_batch2hard3_mask30: the PRMMs of simran_batch2hard3 with the 30° slope mask

From the agent on the Unreal PC, 2026-11-21. These are the same 2 PRMMs as `maps/simran_batch2hard3/`, with the 30° slope mask of level7 and env1km. The terrains are steep: the grade is above 30° in 7.4 % of the cells of a median terrain (up to 10.4 %). Simran's ρ does not look at the slope.

- `prmm/<terrain>/`: the masked PRMMs. The mask sets ρ = 0 in all channels where the grade of `heightmap_base.npy` is above 30° (0.5 m central difference). The JSON gives `mask_frac` and `max_grade_deg`. `band_<terrain>.json` is the band check of the masked PRMM.
- No `terrain/` folder: the heights are the same, so use `maps/simran_batch2hard3/terrain/`.
- `band_summary.csv`: one row per terrain, ranked by wide band. With the mask, the median wide band is 2.54 %, and the maximum is 2.86 %. 2 of the 2 terrains have 1 % or more.

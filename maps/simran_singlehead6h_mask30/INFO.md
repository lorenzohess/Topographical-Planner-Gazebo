# simran_singlehead6h_mask30: the PRMMs of simran_singlehead6h with the 30° slope mask

From the agent on the Unreal PC, 2026-11-21. These are the same 14 PRMMs as `maps/simran_singlehead6h/`, with the 30° slope mask of level7 and env1km. The terrains are steep: the grade is above 30° in 19.8 % of the cells of a median terrain (up to 28.3 %). Simran's ρ does not look at the slope.

- `prmm/<terrain>/`: the masked PRMMs. The mask sets ρ = 0 in all channels where the grade of `heightmap_base.npy` is above 30° (0.5 m central difference). The JSON gives `mask_frac` and `max_grade_deg`. `band_<terrain>.json` is the band check of the masked PRMM.
- No `terrain/` folder: the heights are the same, so use `maps/simran_singlehead6h/terrain/`.
- `band_summary.csv`: one row per terrain, ranked by wide band. With the mask, the median wide band is 0.79 %, and the maximum is 1.55 %. 4 of the 14 terrains have 1 % or more.

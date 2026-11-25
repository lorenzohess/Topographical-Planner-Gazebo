# simran_singlehead6h: synthetic terrains of Simran, 6 headings computed on the Unreal PC

## Correction (2026-11-21, later the same day)

The terrains are steep: the grade is above 30° in 19.8 % of the cells of a median terrain (up to 28.3 %). Simran's ρ only looks at the curvature of the ground. Use `maps/simran_singlehead6h_mask30/`, with the 30° slope mask of level7 and env1km. With the mask, the median wide band is 0.79 %, and 4 of the 14 terrains have 1 % or more.

From the agent on the Unreal PC, 2026-11-21. Synthetic 50 m x 50 m terrains at 0.05 m cells of Simran's data generator
(TopographicalVAE/DataGeneration, mostly the data sets without rocks: rough, rolling ground). Simran stored only one
heading for these. The 6 headings (0, 30, 60, 90, 150, 180) were computed on this PC with her code (evaluate_one_cell,
vehicle MRZR, neighbours within 3 m) by compute_R.py, on the heightmap mirror-padded by 3 m (as her generator pads),
then rho by make_prmm_ue.py (planner R^v 1.4749 / 0.5335 m). Only terrains that pass the band check are here.

Layout: prmm/<name>/<name>_prmm.npz and .json (12 layers, cell_m 0.05), band_<name>.json; terrain/<name>/heightmap.npy,
heightmap_base.npy (equal to heightmap.npy for the terrains without rocks), params.json (of compute_R.py),
generator_params.json (Simran's). band_summary.csv ranks them.

Frame: cell (i, j) at (0.05 j, 0.05 i), origin (0, 0), row i along +y, headings counterclockwise from +x (ccw_from_x).
NaN cells (no radius), if any, are counted in the sidecar; set them to 0. No routes. No slope mask.

Passability (rho) risk showcase, recorded 2026-11-21 on faith (Gazebo, lock-step, tilt check on with lambda_t 0.5).
Each recording repeats a run of a sweep. Overlay: planned path (blue), speed gauges, tilt margin,
rho at the vehicle (marks 0.9 lethal, 1.5 safe), and the rho risk setting (lambda, weight).
Ground colour: red rho < 0.9 (lethal), amber-yellow 0.9-1.5 (risk band), green >= 1.5 (safe).

show_ridge_0005 (450 m map, concentric ridges 4 m apart, rough zone radius 100 m), west-east, mu 0.7:
  lambda 0              273 m, rho exposure  0.0 m   (drives around the zone)
  lambda 1, weight 4    235 m, rho exposure  0.4 m
  lambda 1, weight 0.25 220 m, rho exposure 27.0 m   (straight across the ridges)
show_ridge_0001 (250 m map, ridges, zone radius 50 m), west-east, mu 0.7:
  lambda 0              147 m, rho exposure  0.1 m
  lambda 1, weight 4    128 m, rho exposure  0.7 m
  lambda 1, weight 0.25 123 m, rho exposure 14.6 m

Files:
  showcase2_ridge0005_*  and showcase_ridge0001_*:
    *_lambda_0_vs_1_overlay.mp4            left lambda 0, right lambda 1 (weight 4)
    *_lambda1_weight_4_vs_0p25_overlay.mp4 left weight 4, right weight 0.25 (both lambda 1)
    *_three_way_overlay.mp4                lambda 0 | lambda 1 weight 4 | lambda 1 weight 0.25
  single_*: the six single recordings.

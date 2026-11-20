"""Launch arguments shared by the loop's launch files: name -> (default, description)."""

ARGS = {
    'scenario': ('terrain_0100_sw_ne', 'ssp scenario (start, goal, PRMM)'),
    'mu': ('0.7', 'friction: planner default_mu and design_mu'),
    'window_m': ('20.0', 'search window [m]'),
    'start_mode': ('committed', 'search start: snapped | committed'),
    'reuse_same_start': ('true', 'committed: search only when the start node (or v_plan) changes; the same start '
                                 'on the same map gives the same plan'),
    'rho_point': ('leading', 'footprint:=point only: where rho is read: leading (front driving forward, rear in '
                             'reverse) | rear_axle'),
    'prmm_heading': ('ccw_from_x', 'PRMM heading index: ccw_from_x (h = yaw: 0 along +x, counterclockwise) | cw_from_y (h = 90 deg - yaw)'),
    'vehicle': ('box', 'box (body at wheel-center height, as the PRMM assumes) or detailed (MRZR D4 model); '
                       'also the body of the planner footprint'),
    'footprint': ('underbody', 'cells checked under the vehicle: underbody (body) | full (body and tyres) | '
                               'point (one line of cells, at rho_point)'),
    'footprint_margin_m': ('0.1', 'footprint margin on every side [m]'),
    'heuristic_cell_m': ('1.0', 'block size of the heuristic h_2D [m]; 0.1 (the PRMM cell) = ssp\'s full-resolution heuristic'),
    'crop_margin_m': ('10.0', 'perception stub: crop half-size = window / 2 + this [m]'),
    'lower_speed': ('true', 'lower v_target in steps when no plan exists'),
    'plan_time_cap_s': ('auto', 'wall-clock limit of one search [s], from the second tick; 0 or auto = none, only '
                                'the expansion limit (the same result on each computer); gz_loop.launch.py makes '
                                'auto 2.0 for step_mode:=realtime'),
    'ssp_overrides': ('{}', 'ssp settings as JSON with dotted keys, applied last, e.g. '
                            '{"costfield.risk_lambda": 0.5, "vehicle.speed_kmh": 10}'),
    'run_dir': ('/tmp/lattice_loop', 'output directory'),
    'rocks': ('true', 'world has rocks (for the heightmap logged at stops)'),
    'max_sim_time_s': ('300.0', 'run time limit [s of sim time]'),
    'stuck_time_s': ('10.0', 'stopped this long while commanded to move: stuck'),
    'meta_json': ('{}', 'extra fields for summary.json'),
    'lookahead_min_m': ('1.5', 'pure pursuit: minimum lookahead [m]'),
    'lookahead_gain_s': ('0.25', 'pure pursuit: lookahead per m/s [s]'),
    'steer_feedback': ('0.0', 'controller: curvature feedback gain K; 0 = plain pure pursuit'),
    'a_lat_max': ('2.5', 'controller: speed limit sqrt(a_lat_max / kappa) on the path ahead [m/s^2]; 0 = off'),
}

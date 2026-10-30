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
    'prmm_heading': ('cw_from_y', 'PRMM heading index: cw_from_y (h = 90 deg - yaw, the brief) | ccw_from_x (h = yaw)'),
    'vehicle': ('box', 'box (body at wheel-center height, as the PRMM assumes) or detailed (MRZR D4 model); '
                       'also the body of the planner footprint'),
    'footprint': ('underbody', 'cells checked under the vehicle: underbody (body) | full (body and tyres) | '
                               'point (one line of cells, at rho_point)'),
    'footprint_margin_m': ('0.1', 'footprint margin on every side [m]'),
    'crop_margin_m': ('10.0', 'perception stub: crop half-size = window / 2 + this [m]'),
    'lower_speed': ('true', 'lower v_target in steps when no plan exists'),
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

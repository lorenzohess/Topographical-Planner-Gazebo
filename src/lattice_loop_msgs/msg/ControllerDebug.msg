std_msgs/Header header
int8 gear                    # +1 forward, -1 reverse, 0 stopped
float64 v_ref                # speed reference after cap, gear and stopping limits [m/s]
float64 v_cmd                # commanded speed (linear.x) [m/s]
float64 v_measured           # true signed speed [m/s]
float64 kappa                # commanded curvature of the rear-axle path [1/m]
float64 lookahead_m
float64 cross_track_m        # signed lateral distance to the path (left of the path positive)
float64 heading_error_rad
float64 remaining_m          # distance to the end of the current gear segment
float64 target_x             # lookahead point (map)
float64 target_y

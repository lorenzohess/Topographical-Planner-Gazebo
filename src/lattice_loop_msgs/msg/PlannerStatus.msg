# One per replan tick.
std_msgs/Header header
string status                # goal | frontier | no_path | expansion_cap | time_cap | goal_plan | goal_reached
string start_mode            # snapped | committed
int32 start_i                # search start node: column, row, heading bin
int32 start_j
int32 start_k
float64 plan_time_s          # wall time of this tick's searches (0 when no search ran)
int32 searches               # searches run this tick (more than 1 when v_target was lowered)
int32 expansions
int32 rejected               # window exits rejected by the dead-end check
float64 v_plan
float64 v_target
float64 v_measured
float64 tracking_error_m     # distance from the vehicle to the path published at the previous tick
float64 goal_distance_m
int32 start_exempt_cells     # lethal cells under the footprint at the search start, ignored (0: none)
int32 tilt_exempt_cells      # CG cells the tilt check ignored at the search start (0: none)

# Speed limit the planner hands the controller with each path (same stamp as the path).
std_msgs/Header header
float64 v_plan               # cap [m/s]: the speed the plan was checked at; the controller never exceeds it
float64 v_target             # planner's target speed [m/s]
float64 v_measured           # measured speed the planner used [m/s]
bool stop_at_end             # the path ends in a stop (goal, or nothing planned beyond it)

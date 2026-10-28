# PRMM and friction around the vehicle, cut from the full map (perception stub output).
# Grid layout as the PRMM: cell (row r, col c) is at map (x, y) = (cell_m * c, cell_m * r).
# The crop is clipped to the PRMM, so it can be smaller than requested at the map edge.

std_msgs/Header header       # stamp: the vehicle state it was cut for; frame_id: map
float64 cell_m               # cell size [m]
int32 origin_col             # PRMM column of the crop's column 0
int32 origin_row             # PRMM row of the crop's row 0
int32 rows
int32 cols
float32[] headings_deg       # PRMM data headings psi (0 = +y, clockwise), one per layer
float32[] rho_lg             # longitudinal ratio, [heading][row][col], row-major
float32[] rho_lr             # lateral ratio, same layout
float32[] mu                 # friction coefficient, [row][col]

# RBE550 – State Lattice Planning for the Polaris MRZR D4

ROS 2 Jazzy + Gazebo Harmonic simulation of a Polaris MRZR D4 driving on
off-road terrain. You send `/cmd_vel`, the vehicle drives with Ackermann
steering, and `/odom` comes back. The PRMM terrain `terrain_0100` (with rocks)
is included, ready to load.

## Quick start

**1. Start the container** (from the `docker/` folder, once):

| Your machine | Command |
|---|---|
| Linux / WSL2, CPU rendering | `docker compose up -d --build` |
| Windows + WSL2 + NVIDIA GPU | `docker compose -f compose.yaml -f compose.wsl-nvidia.yaml up -d --build` |

On Linux, run `xhost +local:` first so Gazebo can open a window (WSLg on
Windows 11 needs nothing).

**2. Build** (inside the container):

```bash
docker exec -it rbe550 bash
cd /ros_ws
colcon build --packages-select stateLattice
source install/setup.bash
```

**3. Load the map with the vehicle:**

```bash
ros2 launch stateLattice sim.launch.py
```

This opens `terrain_0100` (100 × 100 m, with rocks) and puts the MRZR at the
map centre (50, 50). The very first launch takes a few extra seconds to build
the terrain mesh (`terrain.obj`, too large for git).

**4. Drive it** (second terminal: `docker exec -it rbe550 bash`):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

## Loading a map

```bash
# pick the start pose: x, y in metres, heading in degrees (0 = +x / east, 90 = +y / north)
ros2 launch stateLattice sim.launch.py x:=10 y:=49 yaw_deg:=90

# another world: a folder name in /ros_ws/worlds, an .sdf path, or a Gazebo built-in
ros2 launch stateLattice sim.launch.py world:=terrain_0100_norocks
ros2 launch stateLattice sim.launch.py world:=empty.sdf

# also open RViz / run without the Gazebo window
ros2 launch stateLattice sim.launch.py rviz:=true
ros2 launch stateLattice sim.launch.py headless:=true
```

The spawn height is read from the terrain, so you only give x, y and heading.

**Map coordinates.** On `terrain_0100`, Gazebo x, y equal PRMM metres: PRMM
cell (row i, col j) is at (0.1·j, 0.1·i). The data covers 0–99.9 m; up to
102.4 m is filler (Gazebo needs a 1025-cell grid).

### World and vehicle separately

To keep Gazebo running and respawn the vehicle at new poses:

```bash
ros2 launch stateLattice world.launch.py                         # terminal 1: map only
ros2 launch stateLattice spawn.launch.py x:=10 y:=49 yaw_deg:=90 # terminal 2: vehicle
```

Ctrl-C on `spawn.launch.py` removes the vehicle; run it again with another
pose. `world.launch.py` takes `world:=` like `sim.launch.py`.

### Arguments

| Argument | Default | Meaning |
|---|---|---|
| `world` | `terrain_0100` | world name, `.sdf` path, or built-in (`empty.sdf`) |
| `x`, `y` | map centre | start position [m] |
| `yaw_deg` (or `yaw` in rad) | `0` | start heading |
| `rviz` | `false` | also open RViz |
| `headless` | `false` | no Gazebo window |
| `map_x`, `map_y`, `map_yaw_deg` | `0` | where a 2D map's origin sits in Gazebo (see below) |
| `map_tf` | `true` | publish `map → odom` |

## Topics

| Topic | Type | Direction |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | in: `linear.x` [m/s], `angular.z` [rad/s] |
| `/odom` | `nav_msgs/Odometry` | out: wheel odometry |
| `/tf` | `tf2_msgs/TFMessage` | out: `odom → base_footprint` (+ static `map → odom`) |
| `/joint_states`, `/clock` | | out |

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 3.0}, angular: {z: 0.375}}"
```

The vehicle needs forward speed to turn (it can't turn in place). Speed
−5 to +27 m/s, acceleration ±3 m/s² (placeholder).

## Nav2 / 2D map frame

The spawn pose is in the `map` frame, and the launch publishes a static
`map → odom` (the spawn pose), so Nav2 gets `map → odom → base_footprint`.

- **Map built from the PRMM grid:** map = Gazebo world. In the map yaml set
  `origin: [-0.05, -0.05, 0]` (corner of cell (0, 0)).
- **Map whose origin is elsewhere:** pass where that origin is in Gazebo,
  e.g. `map_x:=5 map_y:=-3 map_yaw_deg:=30`. x, y, yaw stay in map coordinates.
- A localizer that publishes `map → odom` itself: `map_tf:=false`.

`map → odom` is fixed at spawn, so the pose drifts with wheel odometry (exact
on flat ground, over-reads on rough terrain).

## Vehicle

| Symbol | Parameter | Value |
|---|---|---|
| r | Tire radius | 0.318853 m |
| w_t | Tire width | 0.22319 m |
| L | Wheelbase | 2.04178 m |
| t_b | Track width | 1.2 m (placeholder) |
| δ_max | Max steering (bicycle model) | 20° → R_min = L / tan 20° = 5.61 m |

Values live at the top of `src/stateLattice/urdf/mrzr_d4.urdf.xacro`; the body
follows L and t_b. Edit the xacro (not `mrzr_d4.urdf`), then rebuild.

- Frames: `base_link` = rear-axle centre (bicycle-model point),
  `base_footprint` = ground below it; x forward, y left, z up.
- Rear-wheel drive, Ackermann front steering.
- **Steering limit:** the simulated minimum turn is 5.61 m like the planner
  (measured 5.56 m). The real front wheels then sit at 22.2° (inner) and 18.2°
  (outer), and the plugin limit is asin(tan 20°) = 21.3°, all computed in the
  xacro. Don't set them to 20°: the turn would grow to 6.06 m.

View the model alone: `ros2 launch stateLattice display.launch.py`.

## Making other worlds

**From the PRMM data** (clone it first as `terrain/`):

```bash
cd /ros_ws
git clone https://gitlab03.wpi.edu/rbe-550/terrain-prmm-data.git terrain
ros2 run stateLattice terrain_to_world terrain/terrain/terrain_0100 --no-rocks  # -> worlds/terrain_0100_norocks
ros2 run stateLattice terrain_to_world terrain/terrain/<name>                   # any other terrain
```

`--no-rocks` uses `heightmap_base.npy` (same ground, rocks removed). Each world
folder also has `preview.png` (PRMM over a hillshade: green = passable at every
heading, yellow = some, red = none) and `metadata.json`.

**Random terrain:**

```bash
cd /ros_ws
ros2 run stateLattice generate_terrain --name offroad_7 --seed 7 --size 300 200 \
    --slope-range 5 45 --hill-density 6 --pit-density 3 --ditch-count 4
ros2 run stateLattice generate_terrain --help
```

Same seed and options give the same world. Generated worlds also have
`occupancy.pgm/.yaml` (Nav2 map), `costmap.png` and `slope.npy`.

Worlds go to `/ros_ws/worlds/<name>/` and load with `world:=<name>`. Only
`terrain_0100` is in git; the others are regenerated with the commands above.

## Layout

```
ros_ws/
├── docker/                    container image + compose files
├── worlds/terrain_0100/       PRMM terrain with rocks (in git, minus terrain.obj)
└── src/stateLattice/
    ├── urdf/mrzr_d4.urdf.xacro    vehicle model
    ├── launch/                    sim, world, spawn, display
    └── stateLattice/              terrain_to_world, terrain_generator
```

## Known limitations

- Gazebo ignores URDF `<mimic>`, so the cockpit steering wheel only turns in
  RViz. The log shows one harmless "does not support mimic constraints" error.
- Odometry comes from wheel rotation, so it drifts on rough terrain.
- Thin rock spikes the PRMM rates passable can stop the vehicle in Gazebo.
- Placeholders: track width, mass (~1250 kg), acceleration limits, suspension.
- L = 2.04 m is close to the 2-seat MRZR; public D4 figures are nearer 2.7 m.
- The package name `stateLattice` isn't lowercase, so ROS prints a harmless
  warning. No lidar/IMU on the vehicle yet.

# CLAUDE.md

Context for Claude Code sessions working on this repository. For setup,
commands, topics and file formats, read `README.md` first. This file adds
what the README doesn't cover: how the machine is set up, decisions already
made, and pitfalls.

## Project

RBE550 (Motion Planning) team project: state lattice planning for a Polaris
MRZR D4 on off-road terrain. This repo is the **simulation side**:

- the vehicle model (`src/stateLattice/urdf/mrzr_d4.urdf.xacro`)
- Ackermann drive in Gazebo (`/cmd_vel` in, `/odom` + `/tf` out)
- the terrain/world generator (`src/stateLattice/stateLattice/terrain_generator.py`)
- a shared Docker setup (`docker/`)

The state lattice planner itself is not in this repo yet. Nav2 is installed
but not wired up.

GitLab: https://gitlab03.wpi.edu/rbe-550/ros2_simulation (branch `main`).
Pushing needs the user's credentials: let the user push, or use a token they
give only for that command (never store it).

## Machine layout (the user's PC)

- The host is WSL2 on Windows. This repo is
  `/home/xquan/dockerStorage/RBE550/ros_ws` on the host and `/ros_ws` inside
  the container.
- ROS, Gazebo and colcon exist **only inside the container `rbe550`**. Run
  them with
  `docker exec rbe550 bash -c 'source /opt/ros/jazzy/setup.bash; source /ros_ws/install/setup.bash; …'`.
  The container runs as root; `check_urdf` and `gz` are available there
  after sourcing ROS.
- The user's **running** container comes from their own files,
  `/home/xquan/dockerStorage/RBE550/{Dockerfile,compose.yaml}` (image
  `geconf/rbe550`). `ros_ws/docker/` is a **separate copy for teammates**
  (image `rbe550-ros2-sim`, CPU base setup plus a WSL2/NVIDIA add-on). Don't
  edit the user's own files, and don't rebuild or retag `geconf/rbe550`. To
  test `docker/`, build under a throwaway tag, run a throwaway container
  (`docker run --rm`, repo mounted read-only), then delete the image.
  `docker compose up` from `docker/` would clash with the running container's
  name, `rbe550`.
- Nav2 was installed into the running container by hand with apt. The
  teammate Dockerfile installs it too; the user's own Dockerfile does not.
- GPU: the container already has the NVIDIA GPU (CUDA through `/dev/dxg` and
  the WSL driver libraries; OpenGL through Mesa d3d12 on the RTX 4080).

## Workflow rules

- **Edit the xacro, never `mrzr_d4.urdf`.** The launch files run xacro
  directly. The plain `.urdf` is generated and gitignored. Regenerate it
  only to run `check_urdf`.
- **Rebuild after editing** URDF, launch or world files (ament_python copies
  them into `install/`): `cd /ros_ws && colcon build --packages-select stateLattice`.
- **Worlds are generated; only `worlds/terrain_0100` (with rocks) is
  committed**, minus its ~200 MB `terrain.obj`. `world.launch.py` rebuilds a
  missing `terrain.obj` from `heights.npy` (`stateLattice/world_files.py`,
  ~6 s, byte-identical). Everything else in `/worlds/` and
  `src/stateLattice/worlds/` is gitignored; the README has the commands to
  regenerate worlds, and each world's options are in its `metadata.json`.
- **Default world is `terrain_0100`**, spawn defaults to the data centre
  (49.95, 49.95). `world:=` takes a folder name in `/ros_ws/worlds` (or the
  package's worlds), an `.sdf` path, or a gz built-in (`find_world`).
- Ignored as well: `build/`, `install/`, `log/`, `.venv/`, `.backup/`.
  Commit only source.
- Commit or push only when the user asks.

## Launch files

`sim.launch.py` includes `world.launch.py` (Gazebo + `/clock`) and
`spawn.launch.py` (vehicle + rsp + vehicle bridge, with `remove_on_exit:=false`).
Standalone `spawn.launch.py` finds the running world through `gz service -l`
and removes the vehicle on Ctrl-C (an `OnShutdown` handler calling
`/world/<name>/remove`).

Spawn x/y/yaw are in the 2D `map` frame. `map_x/map_y/map_yaw_deg` give the
map origin in the Gazebo world (default: map = world). spawn.launch.py
converts the pose to the world and publishes a static map -> odom (= spawn
pose in the map), because the Ackermann plugin's odom frame is the spawn
pose (verified 2026-10-10 with a 30°-rotated, offset map: TF matched ground
truth exactly). Nav2 is the planned consumer; `map_tf:=false` hands map ->
odom to a localizer.

When testing from a script, background jobs ignore SIGINT, so a `kill -INT`
never reaches `ros2 launch`. Use `timeout -s INT <secs> ros2 launch …` in the
foreground to simulate Ctrl-C.

## Testing a vehicle change

Run headless on a flat world, drive with `/cmd_vel`, and read `/odom`:

```bash
ros2 launch stateLattice sim.launch.py world:=empty.sdf headless:=true &
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: 1.0}}"
```

To get a turn radius, fit a circle to `/odom` positions in steady state.
Last verified results (2026-10-08):

| Command | Expected | Measured |
|---|---|---|
| 2 m/s straight | 2.00 m/s | 2.00 m/s |
| 3 m/s, R = 8 m | 8.00 m | 7.96 m |
| steering saturated | 5.61 m | 5.56 m (inner 22.2°, outer 18.2°) |

The odometry fit reads about 0.5–1% low, so treat that as noise. To check
that the model rests correctly, use `gz model -m mrzr_d4 -p`: the model
should sit near z = 0 with the suspension compressed about 6–7 mm.

## Decisions already made (don't redo these)

- **Vehicle parameters** come from the team's table: r = 0.318853,
  w_t = 0.22319, L = 2.04178, t_b = 1.2 (placeholder), δ_max = 20°.
  h_g, s, a_lg, a_lr and R_v are planner-side and deliberately not in the
  model. The body is placed relative to the axles, so it follows L and t_b.
- **δ_max = 20° is the bicycle-model angle** (decided 2026-10-08), so
  R_min = L / tan 20° = 5.61 m at the rear-axle centre, matching the
  planner. The xacro computes:
  - `max_inner_steer` = atan(L / (R_min − t_b/2)) ≈ 22.2°, used for the
    steer joint limits
  - the plugin's `<steering_limit>` = asin(tan δ_max) ≈ 21.3°, because the
    plugin caps the turn at R = L / sin(limit), not L / tan(limit)

  Don't set either of these to 20°: that makes the vehicle turn about 6.06 m
  and breaks agreement with the planner.
- **`base_link` is at the rear-axle centre**, the bicycle-model reference
  point. `base_footprint` is on the ground below it and is the model root;
  the odom child frame is `base_footprint`.
- **Rear-wheel drive only.** Driving all four wheels at one speed makes the
  steered front tires slip.
- **Mimic joints don't work in Gazebo.** DART ignores URDF `<mimic>`. The
  front steer joints are independent so the plugin can command them. The
  cosmetic `steering_wheel_joint` mimics the left steer joint, which works
  in RViz only; in Gazebo a spring holds it centred. The launch log shows
  one harmless "does not support mimic constraints" error.
- The terrain visual is an OBJ mesh with the same vertices as the collision
  heightmap, because Gazebo's heightmap visual was misplaced and glossy.

## PRMM terrain repo (`terrain/`)

`ros_ws/terrain/` is a separate clone of
https://gitlab03.wpi.edu/rbe-550/terrain-prmm-data (Simran's terrains plus the
PRMMs). Its README defines the data. Key facts:
- PRMM grid index = metres / 0.1, row = y, origin at the corner.
- ρ ≥ 1 means passable.
- About 82% of ρ_lg cells sit at the 5 m ceiling, so treat ρ as pass/fail.
- The lateral channel depends on the placeholder t_b.

SSH (port 22) to gitlab03 is blocked off-campus. Use HTTPS; it needs the
user's credentials or a token (never store one in a URL or file).

`terrain_to_world.py` converts a terrain to a Gazebo world whose xy is in
PRMM metres (checked: the vehicle settles at z = 0.0438 m on ground at
0.044 m, at a spot where a flip or axis swap would put it about 0.25 m
higher). The rocks are already in the heightmap, and `rocks.csv` x/y match
row = y, col = x.

Finding to raise with the team (2026-10-09): in `heightmap.npy`, rocks are
scattered thin spikes (0.1–0.4 m wide, up to about 0.6 m tall), not solid
mounds. The PRMM rates many of them passable (ρ ≥ 1), but in Gazebo a 0.28 m
spike at (43.5, 48.5) stopped the MRZR. That's 88% of the tire radius.

## Open items

- Wheel odometry over-reads on the converted PRMM terrain even without rocks
  (55 m odom vs 38 m true in a 13 s, 3 m/s run on `terrain_0100_norocks`;
  exact on flat ground). This looks like wheel slip or bounce on the bumpy
  0.1 m heightmap. Not investigated yet. Ground-truth localization was
  proposed to the user and not built yet.

- Track width 1.2 m is a placeholder. The mass (about 1.24 t), acceleration
  limits (±3 m/s²) and suspension tuning are estimates.
- L = 2.04 m is close to the AVT-341 MRZR and the 2-seat MRZR; public D4
  figures are nearer 2.7 m. The team needs to confirm where L came from.
- The world's ground friction is μ = 0.9, while the planner's R_μ assumes
  μ = 0.7. This doesn't bind at 20 km/h, where steering limits the radius.
- No lidar or IMU on the vehicle yet. The worlds already load Gazebo's
  sensors and IMU systems.
- Nav2 and the state lattice planner are not connected to the vehicle yet.
- The package name `stateLattice` isn't lowercase, so ROS prints a harmless
  naming warning. Renaming it would touch the launch files, `setup.py` and
  the README.

## Related artifacts (claude.ai)

- Presentation deck "MRZR D4 Simulation":
  https://claude.ai/artifact/MVAbt1m1QDKiXAfTQBNkVH. Slide 2 still shows
  the old 6.06 m turning radius and options A/B; it needs updating to the
  20° bicycle-model fix.

# The topography-aware lattice planner in Gazebo: ROS 2 Jazzy, Gazebo Harmonic, the built workspace,
# and the world of the demo route. docs/setup.md, "Procedure D: Docker".
#
#   docker build -t topo-planner .
#   docker/run_demo.sh          # on the host: opens the Gazebo window and drives the demo route
FROM docker.io/library/ros:jazzy-ros-base-noble

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        ros-jazzy-ros-gz ros-jazzy-xacro ros-jazzy-robot-state-publisher ros-jazzy-rosbag2-storage-mcap \
        python3-colcon-common-extensions python3-scipy python3-matplotlib python3-rtree python3-pil \
        python3-pytest mesa-utils git ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws
COPY . /ws

# The Nav2 lattice generator, only for a lattice that is not in the cache of ssp
# (docs/setup.md, "Lattice generator"; the same commit as the cached lattices).
RUN git clone -q --depth 1 --branch jazzy --filter=blob:none --sparse \
        https://github.com/ros-navigation/navigation2 cache/nav2 \
    && cd cache/nav2 && git sparse-checkout set nav2_smac_planner/lattice_primitives \
    && git fetch -q --depth 1 --filter=blob:none origin 0d17014fbb1b1a66e316017b6bab8ef18d243159 \
    && git checkout -q 0d17014fbb1b1a66e316017b6bab8ef18d243159

RUN . /opt/ros/jazzy/setup.sh \
    && colcon build --symlink-install --base-paths src vendor/ros2_simulation/src

# The world of the demo route (docker/demo.sh). Other datasets: docker/demo.sh makes their world at the start.
RUN . /opt/ros/jazzy/setup.sh && . install/setup.sh \
    && DATASET=level7_c100 src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7

ENV GZ_IP=127.0.0.1
CMD ["/ws/docker/demo.sh"]

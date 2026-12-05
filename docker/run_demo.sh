#!/bin/bash
# On the host (Linux with X11 or XWayland): start the container of the Dockerfile with the Gazebo window
# on this display, and run docker/demo.sh in it. docs/setup.md, "Procedure D: Docker".
#
#   docker build -t topo-planner .
#   docker/run_demo.sh
#   ENGINE=podman docker/run_demo.sh                # podman in place of docker
#   GPUS=all docker/run_demo.sh                     # NVIDIA GPU (needs the NVIDIA Container Toolkit)
#   SCENARIO=level7_c100_sw_ne docker/run_demo.sh   # another route (docker/demo.sh)
#   docker/run_demo.sh bash                         # a shell in the container
#
# Intel and AMD GPUs: /dev/dri goes to the container. Without a GPU, Gazebo renders in software: the
# window is slow, but the run is the same (lock-step).
ENGINE=${ENGINE:-docker}
IMAGE=${IMAGE:-topo-planner}
ARGS=(--rm --net=host --ipc=host -e DISPLAY="${DISPLAY:-:0}" -v /tmp/.X11-unix:/tmp/.X11-unix:rw)
[ -t 0 ] && ARGS+=(-it)
[ -e /dev/dri ] && ARGS+=(--device /dev/dri)
[ -n "$GPUS" ] && ARGS+=(--gpus "$GPUS" -e NVIDIA_DRIVER_CAPABILITIES=all)
[ "$ENGINE" = podman ] && ARGS+=(--security-opt label=disable)
for v in SCENARIO HEADLESS WALL_TIMEOUT; do
    [ -n "${!v}" ] && ARGS+=(-e "$v=${!v}")
done
# The container user (root) must be able to open a window on this display.
command -v xhost >/dev/null && xhost +local: >/dev/null
"$ENGINE" run "${ARGS[@]}" "$IMAGE" "$@"
RC=$?
command -v xhost >/dev/null && xhost -local: >/dev/null
exit $RC

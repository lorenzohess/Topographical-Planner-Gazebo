#!/bin/bash
# prmmviz (prmm-tools) on terrain_0100, without Docker, at http://localhost:$PORT (default 8000).
# Runs with `gz_loop.launch.py prmmviz:=true` (or run_loop.sh ... prmmviz:=true), which streams the
# vehicle outline, the plan and the driven trail to it.
#
#   src/lattice_loop_gz/scripts/prmmviz.sh
#
# PRMMVIZ_TOOLS: the prmm-tools checkout (default: next to this repo). The first run makes a venv in
# .venv/prmmviz (ignored) with FastAPI and uvicorn; numpy, matplotlib and Pillow come from the system.
# Needs Ubuntu's python3.12-venv.

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
TOOLS=${PRMMVIZ_TOOLS:-$ROOT/../prmm-tools}
V=$ROOT/.venv/prmmviz
if [ ! -d "$TOOLS/prmmviz/src/prmmviz" ]; then
    echo "prmmviz.sh: no prmm-tools at $TOOLS; set PRMMVIZ_TOOLS" >&2; exit 1
fi
if [ ! -x "$V/bin/uvicorn" ]; then
    python3 -m venv --system-site-packages "$V" \
        || { echo "prmmviz.sh: venv failed; sudo apt install python3.12-venv" >&2; exit 1; }
    "$V/bin/pip" install -q "fastapi>=0.110" "uvicorn[standard]>=0.29" "httpx>=0.27" || exit 1
fi
export PYTHONPATH=$TOOLS/prmmlib/src:$TOOLS/prmmviz/src
export PRMMVIZ_PRMM_DIR=$ROOT/vendor/prmm/terrain_0100 PRMMVIZ_TERRAIN_DIR=$ROOT/vendor/terrain/terrain_0100
exec "$V/bin/uvicorn" prmmviz.app:app --host 127.0.0.1 --port "${PORT:-8000}"

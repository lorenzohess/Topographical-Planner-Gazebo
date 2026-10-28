#!/bin/sh
# One-time setup: create .venv and point it at the external code and data.
#
# Edit these three paths for your machine, or export them before running:
#   NAV2_DIR=~/src/navigation2 PRMM_DATA_DIR=~/data/prmm ./setup.sh
#
#   NAV2_DIR       a navigation2 checkout: the directory that contains nav2_smac_planner/
#   PRMMLIB_DIR    the prmmlib package from prmm-tools: the directory that contains src/prmmlib/
#   PRMM_DATA_DIR  PRMM datasets, one sub-directory per terrain (e.g. terrain_0100/ holding
#                  terrain_0100_prmm.npz and .json). Scenarios name a dataset relative to this.
#
# Nothing is installed into or written to those directories. setup.sh writes .venv/ and
# config/paths.toml (machine-specific, not committed). Re-run it after changing a path.
NAV2_DIR="${NAV2_DIR:-/home/lh/nextcloud-sync/projects/ext.d/navigation2}"
PRMMLIB_DIR="${PRMMLIB_DIR:-../prmm-tools/prmmlib}"
PRMM_DATA_DIR="${PRMM_DATA_DIR:-../prmm-tools/.stage/data/prmm}"

set -e
cd "$(dirname "$0")"

need() {  # need <variable name> <path> <file or directory that must exist inside it>
    if [ ! -e "$2/$3" ]; then
        echo "setup.sh: $1=$2 does not contain $3" >&2
        echo "          edit $1 at the top of setup.sh or export it, then re-run" >&2
        exit 1
    fi
}
need NAV2_DIR "$NAV2_DIR" nav2_smac_planner/lattice_primitives/lattice_generator.py
need PRMMLIB_DIR "$PRMMLIB_DIR" src/prmmlib/__init__.py
need PRMM_DATA_DIR "$PRMM_DATA_DIR" .

NAV2_DIR=$(cd "$NAV2_DIR" && pwd)
PRMMLIB_DIR=$(cd "$PRMMLIB_DIR" && pwd)
PRMM_DATA_DIR=$(cd "$PRMM_DATA_DIR" && pwd)

[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install -q -r requirements.txt

# Make prmmlib and the Nav2 generator importable without installing them.
SP=$(.venv/bin/python -c "import site; print(site.getsitepackages()[0])")
printf '%s\n%s\n' "$PRMMLIB_DIR/src" "$NAV2_DIR" > "$SP/ssp_external.pth"

cat > config/paths.toml <<EOF
# Written by setup.sh. Machine-specific; not committed. Re-run setup.sh to change.
nav2_dir = "$NAV2_DIR"
prmmlib_dir = "$PRMMLIB_DIR"
prmm_data_dir = "$PRMM_DATA_DIR"
EOF

.venv/bin/python -c "import prmmlib, nav2_smac_planner.lattice_primitives.lattice_generator"
echo "ok: NAV2_DIR=$NAV2_DIR"
echo "    PRMMLIB_DIR=$PRMMLIB_DIR"
echo "    PRMM_DATA_DIR=$PRMM_DATA_DIR ($(ls "$PRMM_DATA_DIR" | tr '\n' ' '))"

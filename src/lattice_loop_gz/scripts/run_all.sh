#!/bin/bash
# Stage 4: every lock-stepped run, one after another (planning times are wall clock, so runs do
# not share the CPU). No rocks first, then rocks; mu 0.7, 0.5, 0.3; both scenarios.
#
#   src/lattice_loop_gz/scripts/run_all.sh lead [NAME_FILTER]   rho at the leading edge (the loop's default):
#                                                               runs <name>_lead
#   src/lattice_loop_gz/scripts/run_all.sh rear [NAME_FILTER]   rho at the rear-axle centre, 4 m crop margin:
#                                                               the first set, runs <name>, plus the
#                                                               steering-gain-1 and snapped-start comparisons
#   src/lattice_loop_gz/scripts/run_all.sh rear10 [NAME_FILTER] rear-axle centre with the 10 m crop margin:
#                                                               runs <name>_rear10 (checks the margin alone)
#   src/lattice_loop_gz/scripts/run_all.sh leadyaw [NAME_FILTER] leading edge, PRMM heading index = yaw
#                                                               (prmm_heading:=ccw_from_x): runs <name>_leadyaw
#   src/lattice_loop_gz/scripts/run_all.sh footprint [NAME_FILTER] the current defaults (box vehicle, underbody
#                                                               footprint): runs <name>_fp
# The first four are the sets in RESULTS.md: rho read on one line of cells (footprint:=point), the
# detailed vehicle, a search every tick. They overwrite those runs' folders in results/runs.
HERE=$(cd "$(dirname "$0")" && pwd)
SET=${1:-lead}
STAGE4="footprint:=point vehicle:=detailed reuse_same_start:=false"
FILTER=${2:-}
BASE="
swne_norocks_mu07 terrain_0100_sw_ne 0.7 false
nwse_norocks_mu07 terrain_0100_nw_se 0.7 false
swne_norocks_mu05 terrain_0100_sw_ne 0.5 false
nwse_norocks_mu05 terrain_0100_nw_se 0.5 false
swne_norocks_mu03 terrain_0100_sw_ne 0.3 false
nwse_norocks_mu03 terrain_0100_nw_se 0.3 false
swne_rocks_mu07 terrain_0100_sw_ne 0.7 true
nwse_rocks_mu07 terrain_0100_nw_se 0.7 true
swne_rocks_mu05 terrain_0100_sw_ne 0.5 true
nwse_rocks_mu05 terrain_0100_nw_se 0.5 true
swne_rocks_mu03 terrain_0100_sw_ne 0.3 true
nwse_rocks_mu03 terrain_0100_nw_se 0.3 true
"
case "$SET" in
  lead)   SUFFIX=_lead;   ARGS="$STAGE4 rho_point:=leading crop_margin_m:=10.0"; EXTRA="" ;;
  rear)   SUFFIX="";      ARGS="$STAGE4 rho_point:=rear_axle crop_margin_m:=4.0"
          EXTRA="
swne_norocks_mu07_steergain1 terrain_0100_sw_ne 0.7 false steer_p_gain:=1.0
swne_norocks_mu07_snapped terrain_0100_sw_ne 0.7 false start_mode:=snapped
" ;;
  rear10) SUFFIX=_rear10; ARGS="$STAGE4 rho_point:=rear_axle crop_margin_m:=10.0"; EXTRA="" ;;
  leadyaw) SUFFIX=_leadyaw; ARGS="$STAGE4 rho_point:=leading crop_margin_m:=10.0 prmm_heading:=ccw_from_x"; EXTRA="" ;;
  footprint) SUFFIX=_fp;  ARGS=""; EXTRA="" ;;
  *) echo "usage: $0 lead|rear|rear10|leadyaw|footprint [NAME_FILTER]"; exit 2 ;;
esac
RUNS=$(echo "$BASE" | awk -v s="$SUFFIX" 'NF {print $1 s, $2, $3, $4}')
RUNS="$RUNS
$EXTRA"
echo "$RUNS" | while read -r name sc mu rocks extra; do
  [ -z "$name" ] && continue
  [ -n "$FILTER" ] && [[ "$name" != *"$FILTER"* ]] && continue
  echo "== $name $(date +%H:%M:%S)"
  "$HERE/run_loop.sh" "$name" "$sc" "$mu" "$rocks" max_sim_time_s:=240.0 $ARGS $extra
done

#!/usr/bin/env bash
# RealCAD real-photo runs (results/realcad/PLAN.md), started in the background like run_b.sh.
# Two settings, the same method flags, Gemini writes round 0 (no cadrille start):
#   img  data/generated/targets/realcad_test50     VGGT cameras + depth, SAM masks (GT-free)
#   cam  data/generated/targets/realcad_test50_gt  GT-fit cameras + GT depth (oracle bound)
# The arms of a setting run in ONE refine.py call per part, so they share round 0.
#
# Arms: geo = ours (measured residuals + gate); premise = the same loop judged by the VLM
# itself (target vs its own render), the baseline of PLAN.md H2; vlm = CADCodeVerify-style.
#   bash run_realcad.sh pilot        # the 2 dev parts: img (geo,premise) + cam (geo,premise)
#   bash run_realcad.sh main         # the 48 eval parts: img (geo,premise) + cam (geo)
#   bash run_realcad.sh full         # the 48 eval parts, 2x2: img (geo,premise) + cam (geo,premise)
#   bash run_realcad.sh campremise   # after main: the missing cell, premise on the oracle setting
#                                    # (its own round 0, so not paired by start with rc_cam)
#   bash run_realcad.sh imgvlm       # optional: vlm on image-only (its own round 0)
#   LANES_IMG=4 LANES_CAM=2 bash run_realcad.sh main    # lanes per setting (default 4 / 2)
#   DRY=1 bash run_realcad.sh main   # print each lane's command, start nothing
#   PARTS_FILE=some_parts.txt bash run_realcad.sh main   # only these parts (e.g. reruns)
# Free end-to-end check (no model):
#   LIMIT=2 EXTRA="--backend echo --rounds 1" PREFIX=smoke- bash run_realcad.sh main
#
# Build the targets first (free, ~1 min):
#   uv run python data/realcad_targets.py --split data/realcad/test50
#   uv run python data/realcad_targets.py --split data/realcad/test50_gt
# Progress:  uv run python check_runs.py --glob 'runs/*_rc_*' --parts data/realcad/test50_eval.txt
# Score:     uv run python realcad_eval.py          (pilot: --glob 'runs/*_rcpilot_*' --parts data/realcad/test50_dev.txt)
# Stop all:  pkill -f "refine.py.*--name .*rc"
# Keep the charger in and the lid open: on macOS the renderer needs the display (caffeinate
# -dims keeps it on; refine.py pauses, up to 12 h, while it is off).
set -euo pipefail
cd "$(dirname "$0")"

MODE=${1:-}
# the method (PLAN.md "Method"): fit every program to the SAM silhouettes, start from the
# silhouettes' visual hull, keep an edit only if the silhouettes improve, show the agent
# depth only up to a per-view scale and shift (VGGT depth has no metric scale, so metric
# depth-based view weights are also off)
FLAGS="--mask-fit --bbox-from masks --gate-signal mask --depth-align scale_shift --no-weights --rounds 6"
case "$MODE" in
  pilot)      PARTS=data/realcad/test50_dev.txt;  TAG=rcpilot; RUNS=("img|geo,premise" "cam|geo,premise") ;;
  main)       PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("img|geo,premise" "cam|geo") ;;
  full)       PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("img|geo,premise" "cam|geo,premise") ;;
  campremise) PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("campremise|premise") ;;
  imgvlm)     PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("imgvlm|vlm") ;;
  *) echo "usage: bash run_realcad.sh pilot|main|full|campremise|imgvlm"; exit 1 ;;
esac
PARTS=${PARTS_FILE:-$PARTS}     # e.g. a list of parts to rerun

dir_of() { case "$1" in img|imgvlm) echo data/generated/targets/realcad_test50 ;;
                         cam|campremise) echo data/generated/targets/realcad_test50_gt ;; esac; }
P=()
while IFS= read -r p; do [ -n "$p" ] && P+=("$p"); done < "$PARTS"
[ -n "${LIMIT:-}" ] && P=("${P[@]:0:$LIMIT}")
case "${EXTRA:-}" in *"--backend echo"*) ;; *)
  grep -q '^GOOGLE_CLOUD_PROJECT=..*' .env || { echo "set GOOGLE_CLOUD_PROJECT in .env"; exit 1; } ;;
esac
mkdir -p logs

for spec in "${RUNS[@]}"; do
  setting=${spec%%|*}; arms=${spec#*|}
  d=$(dir_of "$setting")
  want=$(case "$setting" in (img|imgvlm) echo False ;; (*) echo True ;; esac)   # oracle targets say they use the GT
  for p in "${P[@]}"; do
    [ -f "$d/$p/internal/info.json" ] || { echo "missing target $d/$p (build the targets, see the top)"; exit 1; }
    uv run python -c "import json,sys; i=json.load(open('$d/$p/internal/info.json')); \
sys.exit(0 if str(i.get('uses_ground_truth')) == '$want' else 1)" \
      || { echo "$d/$p: uses_ground_truth is not $want; wrong split for '$setting'"; exit 1; }
  done
  lanes_var="LANES_$(echo "$setting" | tr a-z A-Z)"
  [ "$setting" = campremise ] && lanes_var=LANES_CAM
  [ "$setting" = imgvlm ] && lanes_var=LANES_IMG
  lanes=${!lanes_var:-$(case "$setting" in (img|imgvlm) echo 4 ;; (*) echo 2 ;; esac)}
  [ "$MODE" = pilot ] && lanes=${#P[@]}
  [ "$lanes" -gt "${#P[@]}" ] && lanes=${#P[@]}
  name="${PREFIX:-}${TAG}_${setting}"
  for ((lane = 0; lane < lanes; lane++)); do
    T=()
    for ((i = lane; i < ${#P[@]}; i += lanes)); do T+=("$d/${P[$i]}"); done   # round-robin
    run="${name}_part$((lane + 1))"
    cmd="uv run python refine.py ${T[*]} --arm $arms $FLAGS ${EXTRA:-} --name $run"
    if [ -n "${DRY:-}" ]; then
      echo "$run (${#T[@]} parts): ${cmd//$d\//}"
      continue
    fi
    nohup caffeinate -dims bash -c "echo \"=== $run start \$(date)\"; $cmd; echo \"=== $run end \$(date)\"" \
      > "logs/${run}.log" 2>&1 &
    echo "$run (pid $!): ${#T[@]} parts, arms $arms -> logs/${run}.log"
  done
done
[ -n "${DRY:-}" ] || echo "progress: uv run python check_runs.py --glob 'runs/*_${TAG}_*' --parts $PARTS"

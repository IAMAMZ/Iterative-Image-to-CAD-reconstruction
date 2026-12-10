#!/usr/bin/env bash
# RealCAD real-photo runs, started in the background like run_b.sh.
#
# DEFAULT PROCESS (GT-free; the new judge, results/paperstart/README_paper_table.md):
#   data     the paper's VGGT depth + SAM masks with the consistency-picked cameras (no GT):
#            data/realcad/test50_pc -> data/generated/targets/realcad_test50_pc
#   round 0  Gemini 3.8 Flash one-shot from the photos (no mask fit)
#   loop     6 edit rounds, kept by the camera-free judge (--camfree --judge boxsil: free pose per view,
#            depth-box proportions + outline), arm geo
#   score    realcad_eval.py (the paper's strict rule: an open mesh scores 0)
#     bash run_realcad.sh main         # the 48 eval parts
#     bash run_realcad.sh pilot        # the 2 dev parts
# Options (not the default):
#     --vggt v2    the re-run VGGT data (test50_v2_pc, data/generated/targets/realcad_test50_v2_pc)
#     --cad        print the scoring command with realcad_eval.py --cad (an open mesh's aligned IoU on its
#                  CAD solid instead of 0)
#
# The paper's runs (results/realcad/PLAN.md), unchanged: VGGT cameras (realcad_test50) or GT-fit cameras +
# GT depth (realcad_test50_gt), mask fit + silhouette gate; arms geo, premise (VLM judge), vlm:
#   bash run_realcad.sh paper-pilot | paper-main | paper-full | campremise | imgvlm
#
#   LANES_IMG=4 LANES_CAM=2 bash run_realcad.sh main    # lanes per setting (default 4 / 2)
#   DRY=1 bash run_realcad.sh main   # print each lane's command, start nothing
#   PARTS_FILE=some_parts.txt bash run_realcad.sh main   # only these parts (e.g. reruns)
#   PY=python bash run_realcad.sh main                   # the python to use (default: uv run python)
# Free end-to-end check (no model):
#   LIMIT=2 EXTRA="--backend echo --rounds 1" PREFIX=smoke- bash run_realcad.sh main
#
# Build the targets first (free, a few min):
#   python data/realcad_targets.py --split data/realcad/test50_pc        # default process
#   python data/realcad_targets.py --split data/realcad/test50_v2_pc     # --vggt v2
#   python data/realcad_targets.py --split data/realcad/test50           # paper-* (and test50_gt)
# (the picked-camera splits are committed; to rebuild: data/pose_consistency.py + data/consistency_pose_split.py,
#  each with --vggt v2 for the re-run data)
# Progress:  python check_runs.py --glob 'runs/*_rcbox_*' --parts data/realcad/test50_eval.txt
# Score:     python realcad_eval.py --glob 'runs/*_rcbox_*' --out results/rcbox [--repair] [--cad]
# Stop all:  pkill -f "refine.py.*--name .*rc"
# Keep the machine awake (macOS: caffeinate is used when present; refine.py pauses, up to 12 h, while the
# display is off).
set -euo pipefail
cd "$(dirname "$0")"

MODE=${1:-}; shift || true
VGGT=paper; CAD=
while [ $# -gt 0 ]; do
  case "$1" in
    --vggt) VGGT=$2; shift 2 ;;
    --vggt=*) VGGT=${1#*=}; shift ;;
    --cad) CAD=--cad; shift ;;
    *) echo "unknown option $1"; exit 1 ;;
  esac
done
case "$VGGT" in paper|v2) ;; *) echo "--vggt paper|v2"; exit 1 ;; esac
PY=${PY:-uv run python}
# the method (PLAN.md "Method"): fit every program to the SAM silhouettes, start from the
# silhouettes' visual hull, keep an edit only if the silhouettes improve, show the agent
# depth only up to a per-view scale and shift (VGGT depth has no metric scale, so metric
# depth-based view weights are also off)
PAPER_FLAGS="--mask-fit --bbox-from masks --gate-signal mask --depth-align scale_shift --no-weights --rounds 6"
# the default process: camera-free judge from the Gemini one-shot (results/paperstart)
BOX_FLAGS="--camfree --judge boxsil --bbox-from masks --no-weights --rounds 6 --model gemini-3.8-flash"
FLAGS=$PAPER_FLAGS
V2=$([ "$VGGT" = v2 ] && echo 2 || true)
case "$MODE" in
  pilot)       PARTS=data/realcad/test50_dev.txt;  TAG=rcboxpilot$V2; RUNS=("box|geo"); FLAGS=$BOX_FLAGS ;;
  main)        PARTS=data/realcad/test50_eval.txt; TAG=rcbox$V2;      RUNS=("box|geo"); FLAGS=$BOX_FLAGS ;;
  paper-pilot) PARTS=data/realcad/test50_dev.txt;  TAG=rcpilot; RUNS=("img|geo,premise" "cam|geo,premise") ;;
  paper-main)  PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("img|geo,premise" "cam|geo") ;;
  paper-full)  PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("img|geo,premise" "cam|geo,premise") ;;
  campremise)  PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("campremise|premise") ;;
  imgvlm)      PARTS=data/realcad/test50_eval.txt; TAG=rc;      RUNS=("imgvlm|vlm") ;;
  *) echo "usage: bash run_realcad.sh main|pilot [--vggt v2] [--cad] | paper-pilot|paper-main|paper-full|campremise|imgvlm"
     exit 1 ;;
esac
case "$MODE" in main|pilot) ;; *) [ "$VGGT" = paper ] || { echo "--vggt v2 is for main / pilot"; exit 1; } ;; esac
PARTS=${PARTS_FILE:-$PARTS}     # e.g. a list of parts to rerun

dir_of() { case "$1" in box) [ "$VGGT" = v2 ] && echo data/generated/targets/realcad_test50_v2_pc \
                                                  || echo data/generated/targets/realcad_test50_pc ;;
                         img|imgvlm) echo data/generated/targets/realcad_test50 ;;
                         cam|campremise) echo data/generated/targets/realcad_test50_gt ;; esac; }
P=()
while IFS= read -r p; do p=${p%$'\r'}; [ -n "$p" ] && P+=("$p"); done < "$PARTS"
[ -n "${LIMIT:-}" ] && P=("${P[@]:0:$LIMIT}")
case "${EXTRA:-}" in *"--backend echo"*) ;; *)
  grep -q '^GOOGLE_CLOUD_PROJECT=..*' .env || { echo "set GOOGLE_CLOUD_PROJECT in .env"; exit 1; } ;;
esac
mkdir -p logs
AWAKE=$(command -v caffeinate >/dev/null && echo "caffeinate -dims" || true)

for spec in "${RUNS[@]}"; do
  setting=${spec%%|*}; arms=${spec#*|}
  d=$(dir_of "$setting")
  want=$(case "$setting" in (box|img|imgvlm) echo False ;; (*) echo True ;; esac)   # oracle targets say they use the GT
  for p in "${P[@]}"; do
    [ -f "$d/$p/internal/info.json" ] || { echo "missing target $d/$p (build the targets, see the top)"; exit 1; }
    $PY -c "import json,sys; i=json.load(open('$d/$p/internal/info.json')); \
sys.exit(0 if str(i.get('uses_ground_truth')) == '$want' else 1)" \
      || { echo "$d/$p: uses_ground_truth is not $want; wrong split for '$setting'"; exit 1; }
  done
  lanes_var="LANES_$(echo "$setting" | tr a-z A-Z)"
  [ "$setting" = campremise ] && lanes_var=LANES_CAM
  [ "$setting" = imgvlm ] && lanes_var=LANES_IMG
  [ "$setting" = box ] && lanes_var=LANES_IMG
  lanes=${!lanes_var:-$(case "$setting" in (box|img|imgvlm) echo 4 ;; (*) echo 2 ;; esac)}
  case "$MODE" in *pilot) lanes=${#P[@]} ;; esac
  [ "$lanes" -gt "${#P[@]}" ] && lanes=${#P[@]}
  name="${PREFIX:-}${TAG}_${setting}"
  for ((lane = 0; lane < lanes; lane++)); do
    T=()
    for ((i = lane; i < ${#P[@]}; i += lanes)); do T+=("$d/${P[$i]}"); done   # round-robin
    run="${name}_part$((lane + 1))"
    cmd="$PY refine.py ${T[*]} --arm $arms $FLAGS ${EXTRA:-} --name $run"
    if [ -n "${DRY:-}" ]; then
      echo "$run (${#T[@]} parts): ${cmd//$d\//}"
      continue
    fi
    nohup $AWAKE bash -c "echo \"=== $run start \$(date)\"; $cmd; echo \"=== $run end \$(date)\"" \
      > "logs/${run}.log" 2>&1 &
    echo "$run (pid $!): ${#T[@]} parts, arms $arms -> logs/${run}.log"
  done
done
[ -n "${DRY:-}" ] || echo "progress: $PY check_runs.py --glob 'runs/*_${TAG}_*' --parts $PARTS"
echo "score:    $PY realcad_eval.py --glob 'runs/*_${TAG}_*' --parts $PARTS --out results/$TAG ${CAD}"

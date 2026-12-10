#!/usr/bin/env bash
# Runbook B (results: results/run_b/README.md), started in the background so a closed terminal or a
# logged-out shell doesn't stop it. The configs are split over LANES lanes; each lane runs its
# configs one after another, so at most LANES runs call Gemini at the same time.
#
#   bash run_b.sh              # the 6 required configs, 3 lanes
#   LANES=2 bash run_b.sh      # gentler on the machine and on Vertex
#   bash run_b.sh secondary    # no_detail, no_kernel, signed_resid
#   bash run_b.sh c            # Run C baselines, paired with abl_main_s1 (SEED=1, this Mac):
#                              #   premise     = the same loop judged by the VLM (no residuals)
#                              #   self_refine = Flash looping on its own: no gate, no residuals,
#                              #                 no kernel notes, no attempt memory (E1b)
#   SEED=0 bash run_b.sh c     # on the machine that ran abl_main (seed 0) instead
#   PRO_MODEL=<vertex id> VERTEX_PRICE_INPUT_PER_M=<$> VERTEX_PRICE_OUTPUT_PER_M=<$> \
#     bash run_b.sh pro        # E2a: the stronger model one-shot from the 4 views (--rounds 0)
#                              # + E3: the same model in our harness (as abl_main, seed 0)
#   As planned, E2a on all 36 parts and E3 on 12 only (E3 on all 36 would cost about 3x):
#     ONLY=oneshot_pro bash run_b.sh pro                                  # E2a, 36 parts
#     ONLY=pro_geo PARTS=data/fusion360/e3_pro12.txt bash run_b.sh pro    # E3, 12 parts
#   e3_pro12.txt: 4 parts per band of cadrille's start IoU (< 0.6, 0.6-0.9, > 0.9; the 30
#   parts with a closed GT), the numerically lowest ids in each band, fixed before any Pro run.
#   ONLY=<ids> runs only those configs of the chosen mode (any mode).
# Unattended: start budget_guard.py next to it (stops a config that overspends).
#   DRY=1 bash run_b.sh        # print each lane's commands (targets left out), start nothing
#
# Staged (recommended): every config on 6 parts first (one per stratum), check cost and
# behaviour with check_runs.py, then the other 30 as _part2 (check_runs.py merges them):
#   PARTS=data/fusion360/ablation_batch1.txt bash run_b.sh
#   PARTS=data/fusion360/ablation_batch2.txt SUFFIX=_part2 bash run_b.sh
# Test knobs (for a cheap end-to-end check, not for real runs):
#   LIMIT=2 EXTRA="--backend echo --rounds 1" PREFIX=smoke- bash run_b.sh
#   LIMIT = first N parts only; EXTRA = flags appended last (they win); PREFIX = run-name
#   prefix, so test folders never match check_runs.py's runs/*_abl_* glob.
#
# Progress:  uv run python check_runs.py          (or --watch 600)
# Logs:      logs/run_b_lane<N>.log
# Stop all:  pkill -f "refine.py.*--name abl_"
# Keep the charger in and the lid open: caffeinate -dims keeps the Mac awake only while it has
# power. -d matters: on macOS the renderer needs the display, so a sleeping display makes every
# build fail. refine.py waits and retries those (up to 12 h), so a closed lid pauses the run.
set -euo pipefail
cd "$(dirname "$0")"

T=()
while IFS= read -r p; do [ -n "$p" ] && T+=("data/generated/targets/fusion360/$p"); done \
    < data/fusion360/ablation.txt
[ "${#T[@]}" -eq 36 ] || { echo "expected 36 ablation parts, got ${#T[@]}"; exit 1; }
if [ -n "${PARTS:-}" ]; then  # a subset of the 36, e.g. one batch
  ALL=" ${T[*]} "; T=()
  while IFS= read -r p; do [ -z "$p" ] && continue
    q="data/generated/targets/fusion360/$p"
    case "$ALL" in *" $q "*) T+=("$q") ;; *) echo "$p is not in ablation.txt"; exit 1 ;; esac
  done < "$PARTS"
fi
[ -n "${LIMIT:-}" ] && T=("${T[@]:0:$LIMIT}")
for p in "${T[@]}"; do [ -d "$p" ] || { echo "missing target $p (unpack A's inputs)"; exit 1; }; done
grep -q '^GOOGLE_CLOUD_PROJECT=..*' .env || { echo "set GOOGLE_CLOUD_PROJECT in .env"; exit 1; }

INIT=(--init data/generated/init/cadrille_rl)
case "${1:-required}" in
  required) CONFIGS=(
      "main_s1|${INIT[*]} --arm geo --seed 1"
      "gemini|--arm geo"
      "one_view|${INIT[*]} --arm geo --views worst"
      "no_gate|${INIT[*]} --arm geo --gate off"
      "patience1|${INIT[*]} --arm geo --patience 1"
      "patience2|${INIT[*]} --arm geo --patience 2") ;;
  secondary) CONFIGS=(
      "no_detail|${INIT[*]} --arm geo --no-detail"
      "no_kernel|${INIT[*]} --arm geo --no-kernel"
      "signed_resid|${INIT[*]} --arm geo --residual-view signed") ;;
  c) CONFIGS=(
      "premise_s${SEED:-1}|${INIT[*]} --arm premise --seed ${SEED:-1}"
      "self_refine_s${SEED:-1}|${INIT[*]} --arm premise --gate off --no-kernel --feedback none --seed ${SEED:-1}") ;;
  pro) : "${PRO_MODEL:?set PRO_MODEL to the Vertex Gemini Pro id}"
       : "${VERTEX_PRICE_INPUT_PER_M:?set the Pro input price (USD per M tokens)}"
       : "${VERTEX_PRICE_OUTPUT_PER_M:?set the Pro output price (USD per M tokens)}"
       CONFIGS=("oneshot_pro|--arm geo --rounds 0 --model $PRO_MODEL"
                "pro_geo|${INIT[*]} --arm geo --model $PRO_MODEL") ;;
  *) echo "usage: bash run_b.sh [required|secondary|c|pro]"; exit 1 ;;
esac
if [ -n "${ONLY:-}" ]; then   # only these config ids, e.g. ONLY=oneshot_pro
  keep=()
  for c in "${CONFIGS[@]}"; do case " $ONLY " in *" ${c%%|*} "*) keep+=("$c") ;; esac; done
  [ "${#keep[@]}" -gt 0 ] || { echo "ONLY=$ONLY matches no config of this mode"; exit 1; }
  CONFIGS=("${keep[@]}")
fi
LANES=${LANES:-3}
mkdir -p logs

for ((lane = 0; lane < LANES; lane++)); do
  cmds=""
  for ((i = lane; i < ${#CONFIGS[@]}; i += LANES)); do
    id=${CONFIGS[$i]%%|*}; flags=${CONFIGS[$i]#*|}
    name="${PREFIX:-}abl_$id${SUFFIX:-}"
    cmds+="echo \"=== $name start \$(date)\"; "
    cmds+="uv run python refine.py ${T[*]} --rounds 6 $flags ${EXTRA:-} --name $name; "
    cmds+="echo \"=== $name end \$(date)\"; "
  done
  [ -z "$cmds" ] && continue
  if [ -n "${DRY:-}" ]; then echo "lane $((lane + 1)): $cmds" | sed 's|data/generated/targets/fusion360/[^ ]* ||g'; continue; fi
  nohup caffeinate -dims bash -c "$cmds" > "logs/run_b_lane$((lane + 1)).log" 2>&1 &
  echo "lane $((lane + 1)) (pid $!): $(for ((i = lane; i < ${#CONFIGS[@]}; i += LANES)); do
    printf '%s ' "${CONFIGS[$i]%%|*}"; done)"
done
echo "check progress with: uv run python check_runs.py"

#!/usr/bin/env bash
# GT-pose RealCAD run with depth in the gate: the old rc_cam flags minus --gate-signal mask.
# DRY=1 prints each lane's command and starts nothing.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"   # repo root
S="${SCRATCH:?set SCRATCH to the folder holding the init programs and parts list}"
cd "$REPO"
LANES=12
mapfile -t P < <(grep -v '^\s*$' data/realcad/test50_eval.txt)
[ "${#P[@]}" -eq 48 ] || { echo "expected 48 parts, got ${#P[@]}"; exit 1; }
FLAGS="--arm geo --init $S/camdepth_init --mask-fit --bbox-from masks --depth-align scale_shift --no-weights --rounds 6 --sandbox"
mkdir -p logs
for ((lane = 0; lane < LANES; lane++)); do
  T=()
  for ((i = lane; i < ${#P[@]}; i += LANES)); do T+=("data/generated/targets/realcad_test50_gt/${P[$i]}"); done
  [ "${#T[@]}" -gt 0 ] || { echo "lane $((lane + 1)) has no parts"; exit 1; }
  name="rc_camdepth_part$((lane + 1))"
  cmd="uv run python refine.py ${T[*]} $FLAGS --name $name"
  if [ -n "${DRY:-}" ]; then
    echo "lane $((lane + 1)) (${#T[@]} parts): ${T[*]##*/}"
  else
    nohup $cmd > "logs/$name.log" 2>&1 &
  fi
done
if [ -z "${DRY:-}" ]; then
  sleep 3
  nohup uv run python budget_guard.py --glob 'runs/*_rc_camdepth_*' --parts data/realcad/test50_eval.txt \
    --total-cap 30 --max-per-part 1.5 --min-parts 3 --max-crashed 3 --every 60 --hours 4 \
    > logs/rc_camdepth_guard.log 2>&1 &
  echo "launched $LANES lanes + budget_guard"
fi

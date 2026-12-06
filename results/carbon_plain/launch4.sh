#!/bin/bash
# 4 more parts, one at a time: Carbon one-shot from the 4 photos only (oneshot.py), then Carbon one-shot with the
# first run's inputs (refine.py round 0 only: photos grid + camera descriptions + mask-hull size). No billed retries,
# up to 3 retries on 429, 64k cap, 30-min calls. Stop rule: any call that ends at a limit without an answer stops all.
cd "$(dirname "$0")/../.."
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=4 VERTEX_PRICE_OUTPUT_PER_M=20
export VERTEX_MAX_OUTPUT_TOKENS=65536 VLM_DEADLINE_S=1800 VERTEX_NO_RETRY=1
PY=/c/Users/metom/miniconda3/envs/image-to-cad/python.exe
T=data/generated/targets/realcad_test50_v2_pc
LIMIT='cut off at the output cap|(^|[^0-9.])504([^0-9]|$)|DEADLINE_EXCEEDED|Timeout|timed out|STOP:'
i=${I0:-3}
for p in ${PARTS:-00010361 00052829 00007186 00016424}; do
  if [ ! -f results/carbon_plain/runs/$p/stats.json ]; then     # skip steps already done (resume)
  echo "$(date +%T) $p photos only"
  $PY -X utf8 results/carbon_plain/oneshot.py gemini-4-carbon $p > runs/carbon_plain_$p.console.log 2>&1
  grep -vE "Warning|warn\(" runs/carbon_plain_$p.console.log | tail -3
  grep -qE "$LIMIT" runs/carbon_plain_$p.console.log && { echo "STOPPED by the limit rule"; exit; }
  fi
  if ! ls -d runs/*_carbon_oneshot_part$i/parts/$p/init/solid.stl >/dev/null 2>&1; then
  echo "$(date +%T) $p first-run inputs"
  log=runs/carbon_oneshot_part$i.console.log
  $PY -X utf8 refine.py "$T/$p" --arm geo --camfree --judge boxsil --bbox-from masks --no-weights --repairs 0 \
    --model gemini-4-carbon --rounds 0 --name carbon_oneshot_part$i > $log 2>&1
  grep -E "round 0|crashed|429" $log | tail -3
  grep -qE "$LIMIT" $log && { echo "STOPPED by the limit rule"; exit; }
  fi
  i=$((i+1))
done
echo "all done"

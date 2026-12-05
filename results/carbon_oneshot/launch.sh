#!/bin/bash
# Gemini 4 Carbon writes the first program (one-shot) and 5 edits, boxsil judge, on 2 parts not used in the
# Carbon edit tests (00017637, 00010397; Flash results in results/boxsil/compare.md). Starts at 00:30, one part at
# a time, no retries of any kind (VERTEX_NO_RETRY=1, --repairs 0), 64k output cap, 30-minute calls.
# Stop rule: if any call reaches a limit without an answer (cut off at the 64k cap, or the 30-minute call limit /
# 504), every run stops (results/carbon_oneshot/STOP; the next part does not start).
cd "$(dirname "$0")/../.."
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=4 VERTEX_PRICE_OUTPUT_PER_M=20
export VERTEX_MAX_OUTPUT_TOKENS=65536 VLM_DEADLINE_S=1800 VERTEX_NO_RETRY=1
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
S=results/carbon_oneshot/STOP
LIMIT='cut off at the output cap|504|DEADLINE_EXCEEDED|Timeout|timed out'

now=$(date +%s); start=$(date -d "00:30" +%s); [ "$start" -le "$now" ] && start=$(date -d "tomorrow 00:30" +%s)
[ -n "$NOW" ] && start=$now
echo "waiting until $(date -d @$start)"; sleep $((start - now))

i=1
for p in 00017637 00010397; do
  [ -f $S ] && break
  log=runs/carbon_oneshot_part$i.console.log
  echo "$(date +%T) start $p"
  $PY -X utf8 refine.py "$T/$p" --arm geo --camfree --judge boxsil --bbox-from masks --no-weights --repairs 0 \
    --model gemini-4-carbon --rounds 5 --name carbon_oneshot_part$i > $log 2>&1 &
  pid=$!
  while kill -0 $pid 2>/dev/null; do
    if grep -qE "$LIMIT" $log; then
      echo "$(date +%T) LIMIT reached on $p: $(grep -E "$LIMIT" $log | head -1)"; touch $S
      powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -like '*gemini-4-carbon*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -Confirm:\$false }"
      break
    fi
    sleep 10
  done
  wait $pid 2>/dev/null
  grep -qE "$LIMIT" $log && touch $S
  echo "$(date +%T) end $p: $(grep -E 'round [0-9]+:' $log | tail -1 | sed 's/^ *//')"
  i=$((i+1))
done
[ -f $S ] && echo "STOPPED by the limit rule" || echo "all done"

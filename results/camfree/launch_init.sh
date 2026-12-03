#!/bin/bash
# Round 0 only: Gemini's one-shot programs on the v2 picked-camera targets (new SAM masks, re-run VGGT,
# consistency-picked cameras). Copied to results/camfree/init_r0/ and used as --init by launch.sh.
export KMP_DUPLICATE_LIB_OK=TRUE
PY=${PY:-python}
T=data/generated/targets/realcad_test50_v2_pc
mapfile -t P < <(tr -d '\r' < results/camfree/parts8.txt)
for i in 0 1 2 3; do
  a=${P[$((2*i))]}; b=${P[$((2*i+1))]}
  $PY -X utf8 refine.py $T/$a $T/$b --arm geo --rounds 0 --bbox-from masks --no-weights --model gemini-3.8-flash \
      --name camfree_init_part$((i+1)) > runs/camfree_init_part$((i+1)).console.log 2>&1 &
done
wait
mkdir -p results/camfree/init_r0
for d in runs/*_camfree_init_part*/parts/*/init; do cp "$d/program.py" "results/camfree/init_r0/$(basename "$(dirname "$d")").py"; done
ls results/camfree/init_r0

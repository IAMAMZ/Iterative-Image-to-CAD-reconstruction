#!/bin/bash
# Paired GT-free test: same round-0 programs (init_r0/, written once on the VGGT targets), same flags;
# arm vggt = VGGT cameras + depth (realcad_test50), arm pc = consistency-picked cameras (realcad_test50_pc).
# 4 processes per arm, 2 parts each.
export KMP_DUPLICATE_LIB_OK=TRUE
PY=${PY:-python}
FLAGS="--arm geo --init results/gtfree_pc/init_r0 --mask-fit --bbox-from masks --depth-align scale_shift --no-weights --residual-view signed --rounds 6 --model gemini-3.8-flash"
mapfile -t P < results/gtfree_pc/parts8.txt
for arm in vggt pc; do
  T=data/generated/targets/realcad_test50; [ $arm = pc ] && T=data/generated/targets/realcad_test50_pc
  for i in 0 1 2 3; do
    a=${P[$((2*i))]}; b=${P[$((2*i+1))]}
    $PY -X utf8 refine.py $T/$a $T/$b $FLAGS --name gtfree_${arm}_part$((i+1)) > runs/gtfree_${arm}_part$((i+1)).console.log 2>&1 &
  done
done
wait

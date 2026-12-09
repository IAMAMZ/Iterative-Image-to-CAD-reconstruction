#!/bin/bash
# Gemini one-shot (round 0 only) on the 50 v2 picked-camera targets, two size boxes x two samples:
#   hull       --bbox-from masks      (today: the masks' visual hull through the cameras, X x Y x Z)
#   depthview  --bbox-from depthview  (camera-free depth sizes, longest/middle/shortest; data/depth_box.py)
# 5 processes of 10 parts per run, all 4 runs at once.
export KMP_DUPLICATE_LIB_OK=TRUE
PY=${PY:-python}
T=data/generated/targets/realcad_test50_v2_pc
mapfile -t P < <(tr -d '\r' < results/oneshot_box/parts50.txt)
for box in hull depthview; do
  B=masks; [ $box = depthview ] && B=depthview
  for s in 1 2; do
    for c in 0 1 2 3 4; do
      args=(); for p in "${P[@]:$((10*c)):10}"; do args+=("$T/$p"); done
      $PY -X utf8 refine.py "${args[@]}" --arm geo --rounds 0 --bbox-from $B --no-weights --model gemini-3.8-flash \
          --name oneshot_${box}_s${s}_c$((c+1)) > runs/oneshot_${box}_s${s}_c$((c+1)).console.log 2>&1 &
    done
  done
done
wait

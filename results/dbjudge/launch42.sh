#!/bin/bash
# Confirmation run of dbjudge2 on the other 42 parts of test50_v2: same flags as launch2.sh (depth-box judge,
# fixed sizes, 0.03 margin, 6 rounds). Starting programs: the hull-prompted one-shots of results/oneshot_box
# (sample 1; the same prompt as results/camfree/init_r0), copied to init42/ (source.txt). 5 processes.
export KMP_DUPLICATE_LIB_OK=TRUE
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm geo --camfree --judge depthbox --box-tie 0.03 --init results/dbjudge/init42 --bbox-from masks --no-weights --rounds 6 --model gemini-3.8-flash"
mapfile -t P < <(tr -d '\r' < results/dbjudge/parts42.txt)
for c in 0 1 2 3 4; do
  args=(); for ((k=c; k<${#P[@]}; k+=5)); do args+=("$T/${P[$k]}"); done
  $PY -X utf8 refine.py "${args[@]}" $FLAGS --name dbjudge42_part$((c+1)) > runs/dbjudge42_part$((c+1)).console.log 2>&1 &
done
wait

#!/bin/bash
# Box + outline judge (--judge boxsil: keep iff box change + 2 x face-resting outline change > 0;
# results/judge_bench/combo_variants.md) on all 50 parts, the same starting programs as the depth-box runs
# (init49 = results/camfree/init_r0 + results/dbjudge/init42), otherwise the dbjudge flags. 5 processes.
export KMP_DUPLICATE_LIB_OK=TRUE
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_v2_pc
FLAGS="--arm geo --camfree --judge boxsil --init results/boxsil/init49 --bbox-from masks --no-weights --rounds 6 --model gemini-3.8-flash"
mapfile -t P < <(tr -d '\r' < results/boxsil/parts50.txt)
for c in 0 1 2 3 4; do
  args=(); for ((k=c; k<${#P[@]}; k+=5)); do args+=("$T/${P[$k]}"); done
  $PY -X utf8 refine.py "${args[@]}" $FLAGS --name boxsil_part$((c+1)) > runs/boxsil_part$((c+1)).console.log 2>&1 &
done
wait

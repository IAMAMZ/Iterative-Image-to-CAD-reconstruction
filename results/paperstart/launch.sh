#!/bin/bash
# New judge (boxsil, camera-free) from the paper's own one-shots (runs/2026-11-29_rc_img_part*/parts/<id>/init/program.py,
# copied to the INIT folder) on the paper's VGGT data with consistency-picked cameras (data/realcad/test50_pcpaper).
#   bash results/paperstart/launch.sh                                   # the first 10 parts (parts10.txt, init10/)
#   SET=emptyhull bash results/paperstart/launch.sh                     # parts_emptyhull.txt, init_emptyhull/
#   SET=rest bash results/paperstart/launch.sh                          # parts_rest.txt, init_rest/
cd "$(dirname "$0")/../.."
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
SET=${SET:-10}
case $SET in 10) PARTS=parts10.txt; INIT=init10; NAME=paperstart ;; *) PARTS=parts_$SET.txt; INIT=init_$SET; NAME=paperstart_$SET ;; esac
T=data/generated/targets/realcad_test50_pcpaper
FLAGS="--arm geo --camfree --judge boxsil --init results/paperstart/$INIT --bbox-from masks --no-weights --rounds 6 --model gemini-3.8-flash"
mapfile -t P < <(tr -d '\r' < results/paperstart/$PARTS)
for c in 0 1 2 3; do
  args=(); for i in "${!P[@]}"; do [ $((i % 4)) -eq $c ] && args+=("$T/${P[$i]}"); done
  KMP_DUPLICATE_LIB_OK=TRUE PYTHONIOENCODING=utf-8 nohup $PY -X utf8 refine.py "${args[@]}" $FLAGS --name ${NAME}_part$((c+1)) > runs/${NAME}_part$((c+1)).console.log 2>&1 &
done
wait

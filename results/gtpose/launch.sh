#!/bin/bash
# Old vs new judge at the GT-fit cameras, fixed (no pose search, no mask-fit), on the new masks + depth.
# Targets realcad_test50_gt_vggtdepth_v2_hullscaled: GT-fit cameras, the v2 SAM masks and re-run VGGT depth
# (hull-scaled), i.e. the boxsil run's masks and depth with the GT cameras. 49 parts (00020942 left out).
#   stage oneshot : Gemini 3.8 Flash round 0 on these targets -> results/gtpose/init49/<part>.py
#   stage old     : 6 rounds, the old judge (silhouette + depth gate, depth-align scale_shift)
#   stage new     : 6 rounds, same one-shots, new judge (box + 2 x mask IoU at the GT cameras: --judge boxsil)
# Both loops log the gate's own call (gate_keep); the new loop also logs box and sil_face.
#   stage freeold : 6 rounds, the old judge on the GT-free targets realcad_test50_v2_pc (consistency-picked cameras),
#                   from results/boxsil/init49 (the boxsil / depth-box / VLM-judge one-shots)
#   bash results/gtpose/launch.sh [oneshot] [old] [new] [freeold]   (default: oneshot old new, in order)
cd "$(dirname "$0")/../.."
export KMP_DUPLICATE_LIB_OK=TRUE VERTEX_PRICE_INPUT_PER_M=0.75 VERTEX_PRICE_OUTPUT_PER_M=3.75
PY=${PY:-/c/Users/metom/miniconda3/envs/image-to-cad/python.exe}
T=data/generated/targets/realcad_test50_gt_vggtdepth_v2_hullscaled
COMMON="--arm geo --bbox-from masks --no-weights --depth-align scale_shift --model gemini-3.8-flash"
mapfile -t P < <(tr -d '\r' < "${PARTS:-results/vlmjudge/parts49.txt}")   # PARTS=<file>: a subset (a resume);
# PART0=<n>: number the processes from n+1, so a resume's run folders do not clash with the first ones
STAGES=${*:-oneshot old new}

run5() {   # name, extra flags: N (default 4) processes, parts dealt round-robin
  local name=$1; shift
  local T=${T:-data/generated/targets/realcad_test50_gt_vggtdepth_v2_hullscaled}
  N=${N:-4}; for ((c=0; c<N; c++)); do
    args=(); for ((k=c; k<${#P[@]}; k+=N)); do args+=("$T/${P[$k]}"); done
    $PY -X utf8 refine.py "${args[@]}" $COMMON "$@" --name ${name}_part$((c+1+${PART0:-0})) > runs/${name}_part$((c+1+${PART0:-0})).console.log 2>&1 &
  done
  wait
  echo "$name done $(date +%T)"
}

for s in $STAGES; do
  case $s in
    oneshot)
      run5 gtpose_oneshot --rounds 0
      mkdir -p results/gtpose/init49
      for p in "${P[@]}"; do
        f=$(ls runs/*_gtpose_oneshot_part*/parts/$p/init/program.py 2>/dev/null | tail -1)
        [ -n "$f" ] && cp "$f" results/gtpose/init49/$p.py || echo "no one-shot for $p"
      done
      n=$(ls results/gtpose/init49 | wc -l); echo "$n one-shots"
      [ "$n" -lt 40 ] && { echo "too few one-shots, stopping (check the console logs: 403 / suspension?)"; exit 1; } ;;
    old) run5 gtpose_old --init results/gtpose/init49 --rounds 6 ;;
    new) run5 gtpose_new --init results/gtpose/init49 --rounds 6 --judge boxsil ;;
    freeold)   # old judge on the GT-free targets (consistency-picked cameras), from the boxsil one-shots
      T=data/generated/targets/realcad_test50_v2_pc run5 gtfree_old --init results/boxsil/init49 --rounds 6 ;;
  esac
done
echo "all done $(date +%T)"

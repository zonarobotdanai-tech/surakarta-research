#!/bin/bash
# E9-run01: adu checkpoint (aturan asli, e8_match.py dengan seed unik, warna bergantian, 100 game per pasangan).
LOG=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/eval/progress.log
log(){ echo "[$(date +%T)] $*" >> $LOG; }
pair(){ # A_iter B_iter
  out=i$1_vs_i$2; log "mulai $out"
  sg docker -c "docker run --rm --gpus all -u 1000:1000 -e HOME=/tmp -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -v /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research:/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research -w /workspace rlglab/minizero:latest python3 /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/engine/scripts/e8_match.py --a e9_asli/model/weight_iter_$(($1*200)).pt --b e9_asli/model/weight_iter_$(($2*200)).pt --games 100 --parallel 6 --conf e9_asli/e9_asli.cfg --out /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/eval/$out.csv" > /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/eval/$out.log 2>&1
  log "$out: $(awk -F, 'NR>1{n++; if($3>0)w++; else if($3<0)l++; else d++} END{printf "%d game: menang %d, seri %d, kalah %d", n,w,d,l}' /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/eval/$out.csv)"
}
log "== adu checkpoint E9 dimulai (6 pasangan x 100 game) =="
pair 300 0; pair 100 50; pair 200 100; pair 300 200; pair 300 250; pair 300 100
log "== SELESAI =="

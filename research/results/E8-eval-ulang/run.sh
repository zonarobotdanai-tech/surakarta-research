#!/bin/bash
# Ulang adu checkpoint E8-run01 dan E8-run02 dengan e8_match.py yang sudah diberi seed unik (6020b0b).
LOG=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-eval-ulang/progress.log
log(){ echo "[$(date +%T)] $*" >> $LOG; }
pair(){ # TD conf A_iter B_iter out
  log "mulai $5 ($1: iterasi $3 vs $4)"
  sg docker -c "docker run --rm --gpus all -u 1000:1000 -e HOME=/tmp -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -v /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research:/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research -w /workspace rlglab/minizero:latest python3 /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/engine/scripts/e8_match.py --a $1/model/weight_iter_$(($3*500)).pt --b $1/model/weight_iter_$(($4*500)).pt --games 100 --parallel 6 --conf $2 --out /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-eval-ulang/$5.csv" > /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-eval-ulang/$5.log 2>&1
  log "$5: $(awk -F, 'NR>1{n++; if($3>0)w++; else if($3<0)l++; else d++} END{printf "%d game: menang %d, seri %d, kalah %d", n,w,d,l}' /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-eval-ulang/$5.csv)"
}
log "== ulang adu checkpoint dimulai (6 pasangan x 100 game) =="
pair e8a_asli e8a_asli/e8a_asli.cfg 20 0 run02_i20_vs_i0
pair e8a_asli e8a_asli/e8a_asli.cfg 20 10 run02_i20_vs_i10
pair e8_pilot e8_pilot/e8_pilot.cfg 20 0 run01_i20_vs_i0
pair e8_pilot e8_pilot/e8_pilot.cfg 20 10 run01_i20_vs_i10
pair e8_pilot e8_pilot/e8_pilot.cfg 80 20 run01_i80_vs_i20
pair e8_pilot e8_pilot/e8_pilot.cfg 80 60 run01_i80_vs_i60
log "== SELESAI =="

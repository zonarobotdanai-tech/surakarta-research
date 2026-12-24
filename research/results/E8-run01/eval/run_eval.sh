#!/bin/bash
# E8 analisis 2: iterasi 80 vs iterasi 0 (belum dilatih), 10, 20, 40, 60; 100 game per pasangan,
# warna bergantian, aturan K1 (cfg E8), 50 simulasi. Pengadu: engine/scripts/e8_match.py (GTP).
R=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run01/eval; MZ=/home/pclab212/project/MIni-Research/Rise_Project/minizero; REPO=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research; N=100
log(){ echo "[$(date +%T)] $*" >> $R/progress.log; }
log "== E8 eval mulai: 80 vs 0/10/20/40/60, $N game per pasangan =="
for OPP in 0 10 20 40 60; do
  F=$R/i80_vs_i$OPP.csv; : > $F
  ( while sleep 30; do n=$(($(wc -l < $F)-1)); [ $n -lt 0 ] && n=0
      w=$(awk -F, 'NR>1&&$3>0' $F | wc -l); d=$(awk -F, 'NR>1&&$3==0' $F | wc -l); l=$(awk -F, 'NR>1&&$3<0' $F | wc -l)
      log "  80 vs $OPP: game $n/$N  (iter80 menang $w, seri $d, kalah $l)"; [ $n -ge $N ] && break; done ) &
  W=$!
  sg docker -c "docker run --rm --gpus all -u $(id -u):$(id -g) -e HOME=/tmp -v $MZ:/workspace -v $REPO:$REPO -w /workspace rlglab/minizero:latest python3 $REPO/engine/scripts/e8_match.py --a e8_pilot/model/weight_iter_40000.pt --b e8_pilot/model/weight_iter_$((OPP*500)).pt --games $N --parallel 6 --out $F" > $R/i80_vs_i$OPP.log 2>&1
  rc=$?; sleep 31; kill $W 2>/dev/null
  log "pasangan 80 vs $OPP selesai (exit $rc)"
done
log "== E8 eval SELESAI =="

#!/bin/bash
# Pilot aturan sebelum E9 (dijalankan berurutan, terlepas dari sesi Claude):
#   E8-run02 (A): aturan asli MiniZero   -> env_surakarta_draw_rules=false
#                 (pengulangan dilarang; 50 ply tanpa tangkapan / buntu -> bidak terbanyak menang)
#   E8-run03 (B): pengulangan dilarang + seri -> env_surakarta_draw_rules=true:env_surakarta_repetition_draw=false
#                 (50 ply tanpa tangkapan / buntu -> seri; langkah yang mengulang posisi tidak sah)
# Sama dengan E8-run01 selain aturan: AlphaZero 3 blok, 50 simulasi, 2000 game + 500 langkah/iterasi, 20 iterasi.
# MiniZero: cabang surakarta-k1-rules @ 59cade3. Setelah tiap pilot: analisis akhir permainan + adu checkpoint.
REPO=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research; MZ=/home/pclab212/project/MIni-Research/Rise_Project/minizero; ITER=20
LOG=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run02/progress.log; STATE=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run02/state
log(){ echo "[$(date +%T)] $*" >> $LOG; }

pilot() {   # pilot <run-id> <folder-training> <conf_str> <keterangan>
  RID=$1; TD=$2; CS=$3; OUT=$REPO/research/results/$RID
  echo "$RID $TD $(date +%s)" > $STATE
  log "== $RID mulai: $4 ($ITER iterasi) =="
  ( while sleep 60; do
      it=$(ls $MZ/$TD/sgf 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1); [ -z "$it" ] && continue
      g=$(grep -c '' $MZ/$TD/sgf/$it.sgf); log "$RID: iterasi $it/$ITER | game $g/2000"
    done ) &
  MON=$!
  sg docker -c "docker run --rm --gpus all --shm-size=8g -u $(id -u):$(id -g) -e HOME=/tmp -e container=docker -v $MZ:/workspace -w /workspace rlglab/minizero:latest bash -c 'tools/quick-run.sh train surakarta az $ITER -n $TD -conf_str $CS:nn_num_blocks=3 --color never'" > $OUT/train.log 2>&1
  kill $MON 2>/dev/null
  log "$RID training selesai ($(grep -c 'successfully' $OUT/train.log) = berhasil)"
  python3 $REPO/engine/scripts/e8_analyze.py --train-dir $TD --iters 1,5,10,15,20 --out $OUT/analisis > $OUT/analisis.log 2>&1
  log "$RID analisis akhir permainan selesai"
  for OPP in 0 10; do
    F=$OUT/i20_vs_i$OPP.csv
    sg docker -c "docker run --rm --gpus all -u $(id -u):$(id -g) -e HOME=/tmp -v $MZ:/workspace -v $REPO:$REPO -w /workspace rlglab/minizero:latest python3 $REPO/engine/scripts/e8_match.py --a $TD/model/weight_iter_10000.pt --b $TD/model/weight_iter_$((OPP*500)).pt --games 100 --parallel 6 --conf $TD/$TD.cfg --out $F" > $OUT/i20_vs_i$OPP.log 2>&1
    log "$RID adu 20 vs $OPP: $(awk -F, 'NR>1{n++; if($3>0)w++; else if($3<0)l++; else d++} END{printf "%d game: menang %d, seri %d, kalah %d", n,w,d,l}' $F)"
  done
  log "== $RID SELESAI =="
}

: > $LOG
pilot E8-run02 e8a_asli "env_surakarta_draw_rules=false" "aturan asli MiniZero"
pilot E8-run03 e8b_ulangdilarang "env_surakarta_draw_rules=true:env_surakarta_repetition_draw=false" "pengulangan dilarang, 50 ply/buntu = seri"
rm -f $STATE; log "== KEDUA PILOT SELESAI =="

#!/bin/bash
# E8-run01: pilot training Surakarta 6x6 dengan aturan K1 (env_surakarta_draw_rules=true).
# AlphaZero, 3 blok x 256 channel (seperti paper MiniZero untuk permainan papan), 50 simulasi,
# 2000 game + 500 langkah training (batch 1024) per iterasi, 80 iterasi. Checkpoint tiap iterasi.
# MiniZero: cabang surakarta-k1-rules @ 9a03daa.
ITER=80
cd /home/pclab212/project/MIni-Research/Rise_Project/minizero
T0=$(date +%s)
echo "[$(date +%T)] E8 mulai: $ITER iterasi x 2000 game (aturan K1, 3 blok, 50 simulasi)"
( while sleep 60; do
    it=$(ls e8_pilot/sgf 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1)
    [ -z "$it" ] && continue
    g=$(grep -c '' e8_pilot/sgf/$it.sgf)
    now=$(date +%s); el=$(( now - T0 ))
    done_frac=$(python3 -c "print(($it-1)+$g/2000)")
    eta=$(python3 -c "f=$done_frac; import time; print('-' if f<0.2 else time.strftime('%H:%M', time.localtime($now+$el*($ITER-f)/f)))")
    echo "[$(date +%T)] iterasi $it/$ITER | game $g/2000 | berjalan $((el/3600)) j $(((el%3600)/60)) m | perkiraan selesai $eta"
  done ) &
MON=$!
sg docker -c "docker run --rm --gpus all --shm-size=8g -u 1000:1000 -e HOME=/tmp -e container=docker -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -w /workspace rlglab/minizero:latest bash -c 'tools/quick-run.sh train surakarta az $ITER -n e8_pilot -conf_str env_surakarta_draw_rules=true:nn_num_blocks=3 --color never'" 2>&1 \
 | tee /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run01/train.log \
 | awk '/\[Iteration\] =/ && /\// {it=$0; sub(/.*=====/,"",it); sub(/=====.*/,"",it)}
        /Avg. Game Lengths/ {split($0,a,"] "); len=a[3]}
        /Avg. Game Returns/ {split($0,a,"] "); ret=a[3]}
        /nn step/ {split($0,a,"nn step "); split(a[2],b,","); step=b[1]+0}
        /loss_policy/ {lp=$2} /accuracy_policy/ {ap=$2}
        /loss_value/ {lv=$2; if (step%500==0) {printf("  >> iterasi %s selesai: panjang game %.1f ply, hasil rata-rata %s, loss_value %s, loss_policy %s, akurasi policy %s\n", it, len, ret, lv, lp, ap); fflush()}}
        /successfully|rror/ {print "  " $0; fflush()}'
kill $MON
echo "[$(date +%T)] E8 SELESAI"

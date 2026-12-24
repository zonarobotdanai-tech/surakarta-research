#!/bin/bash
# E8-run01 dilanjutkan: MiniZero "Continue" dari model terakhir (iterasi 7 -> mulai iterasi 8).
# Dijalankan lepas dari sesi (setsid nohup) supaya tidak ikut berhenti saat sesi Claude Code ditutup.
ITER=80
cd /home/pclab212/project/MIni-Research/Rise_Project/minizero
START=$(date +%s); START_IT=$(( $(ls e8_pilot/model/*.pt | wc -l) ))
echo "$START $START_IT" > /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run01/resume_start
echo "[$(date +%T)] E8 DILANJUTKAN dari iterasi $START_IT/$ITER"
( while sleep 60; do
    it=$(ls e8_pilot/sgf 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1)
    [ -z "$it" ] && continue
    g=$(grep -c '' e8_pilot/sgf/$it.sgf)
    now=$(date +%s); el=$(( now - START ))
    eta=$(python3 -c "
import time
f=($it-$START_IT)+$g/2000; left=($ITER-$it+1)-$g/2000
print('-' if f<0.2 else time.strftime('%H:%M', time.localtime($now+$el*left/f)))")
    echo "[$(date +%T)] iterasi $it/$ITER | game $g/2000 | perkiraan selesai $eta"
  done ) &
MON=$!
printf 'Cyy' | sg docker -c "docker run -i --rm --gpus all --shm-size=8g -u 1000:1000 -e HOME=/tmp -e container=docker -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -w /workspace rlglab/minizero:latest bash -c 'tools/quick-run.sh train surakarta az $ITER -n e8_pilot -conf_str env_surakarta_draw_rules=true:nn_num_blocks=3 --color never'" 2>&1 \
 | tee -a /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run01/train.log \
 | awk '/\[Iteration\] =/ && /\// {it=$0; sub(/.*=====/,"",it); sub(/=====.*/,"",it)}
        /Avg. Game Lengths/ {split($0,a,"] "); len=a[3]}
        /Avg. Game Returns/ {split($0,a,"] "); ret=a[3]}
        /nn step/ {split($0,a,"nn step "); split(a[2],b,","); step=b[1]+0}
        /loss_policy/ {lp=$2} /accuracy_policy/ {ap=$2}
        /loss_value/ {lv=$2; if (step%500==0) {printf("  >> iterasi %s selesai: panjang game %.1f ply, hasil rata-rata %s, loss_value %s, loss_policy %s, akurasi policy %s\n", it, len, ret, lv, lp, ap); fflush()}}
        /has existed|successfully|rror/ {print "  " $0; fflush()}'
kill $MON
echo "[$(date +%T)] E8 SELESAI"

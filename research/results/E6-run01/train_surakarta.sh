#!/bin/bash
# E6 langkah 4: training singkat Surakarta (AlphaZero, pengaturan bawaan MiniZero: 50 simulasi,
# 1 blok x 256 channel, 2000 game/iterasi, 500 langkah training/iterasi), 3 iterasi, ukur throughput.
cd /home/pclab212/project/MIni-Research/Rise_Project/minizero
echo "[$(date +%T)] training Surakarta mulai (3 iterasi x 2000 game)"
( while sleep 60; do
    it=$(ls e6_surakarta/sgf 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1)
    [ -n "$it" ] && echo "[$(date +%T)]   iterasi $it: $(grep -c '' e6_surakarta/sgf/$it.sgf) / 2000 game selesai"
  done ) &
MON=$!
sg docker -c "docker run --rm --gpus all --shm-size=8g -u 1000:1000 -e HOME=/tmp -e container=docker -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -w /workspace rlglab/minizero:latest bash -c 'tools/quick-run.sh train surakarta az 3 -n e6_surakarta --color never'" 2>&1 | tee /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E6-run01/train_surakarta.log | grep --line-buffered -E "Iteration\] =|Avg. Game Lengths|Avg. Game Returns|loss_value|loss_policy|accuracy_policy|successfully|rror" | sed -u "s/^/  /"
kill $MON
echo "[$(date +%T)] TRAINING SURAKARTA SELESAI"

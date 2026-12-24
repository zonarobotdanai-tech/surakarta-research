#!/bin/bash
# E9-run01: training penuh Surakarta 6x6, aturan asli MiniZero (pilihan B, 24 Des 2026).
#   env_surakarta_draw_rules=false: pengulangan dilarang; 50 ply tanpa tangkapan / buntu -> bidak terbanyak menang.
#   AlphaZero, 3 blok, 50 simulasi, 2000 game + 200 langkah training per iterasi (seperti paper MiniZero), 300 iterasi.
# MiniZero: cabang surakarta-k1-rules @ 59cade3. Dijalankan terlepas dari sesi Claude (setsid nohup).
LOG=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/progress.log
log(){ echo "[$(date +%T)] $*" >> $LOG; }
echo "e9_asli $(date +%s)" > /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/state
log "== E9-run01 mulai: aturan asli MiniZero, 300 iterasi, 200 langkah training/iterasi =="
( while sleep 60; do
    it=$(ls /home/pclab212/project/MIni-Research/Rise_Project/minizero/e9_asli/sgf 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1); [ -z "$it" ] && continue
    log "iterasi $it/300 | game $(grep -c '' /home/pclab212/project/MIni-Research/Rise_Project/minizero/e9_asli/sgf/$it.sgf)/2000"
  done ) &
MON=$!
sg docker -c "docker run --rm --gpus all --shm-size=8g -u 1000:1000 -e HOME=/tmp -e container=docker -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -w /workspace rlglab/minizero:latest bash -c 'tools/quick-run.sh train surakarta az 300 -n e9_asli -conf_str env_surakarta_draw_rules=false:nn_num_blocks=3:actor_num_simulation=50:learner_training_step=200 --color never'" >> /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/train.log 2>&1
kill $MON 2>/dev/null
log "training selesai ($(grep -c 'successfully' /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/train.log) = berhasil)"
python3 /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/engine/scripts/e8_analyze.py --train-dir e9_asli --iters 1,50,100,150,200,250,300 --rules asli --out /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/analisis > /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/analisis.log 2>&1
log "analisis akhir permainan selesai"
rm -f /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run01/state; log "== E9-run01 SELESAI =="

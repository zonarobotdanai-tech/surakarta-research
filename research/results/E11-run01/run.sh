#!/bin/bash
# E11-run01: harness K3 pertama. Set uji dari database (5 kelas x 300.000 sampel, surakarta_e10 --moves 1),
# lalu network mentah checkpoint E9-run01 (iter 0, 50, 100, 150, 200, 300) dinilai: akurasi value dan blunder.
LOG=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/progress.log
log(){ echo "[$(date +%T)] $*" >> $LOG; }
log "== E11-run01 mulai =="
for c in 3v3 4v3 4v4 5v3 6v2; do
  /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/engine/build/surakarta_e10 --db /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/engine/db --class $c --samples 300000 --seed 11 --moves 1 --out /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset/$c.csv >> /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset.log 2>&1
  gzip -f /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset/$c.csv; log "set uji $c selesai"
done
M=""; N=""; for it in 0 50 100 150 200 300; do M="$M e9_asli/model/weight_iter_$((it*200)).pt"; N="$N i$it"; done
for h in repeat empty; do
  log "evaluasi network (riwayat=$h) mulai"
  sg docker -c "docker run --rm --gpus all -u 1000:1000 -e HOME=/tmp -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -v /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research:/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research -w /workspace rlglab/minizero:latest python3 /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/engine/scripts/k3_eval.py --set /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset/3v3.csv.gz /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset/4v3.csv.gz /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset/4v4.csv.gz /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset/5v3.csv.gz /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/testset/6v2.csv.gz --models $M --names $N --history $h --per-position i300 --out /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01" > /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/eval_$h.log 2>&1
  grep -E "^i[0-9]+:|dimuat" /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E11-run01/eval_$h.log | sed 's/^/   /' >> $LOG
  log "evaluasi network (riwayat=$h) selesai"
done
log "== SELESAI =="

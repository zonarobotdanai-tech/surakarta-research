#!/bin/bash
# E6: build MiniZero (tictactoe + surakarta) di dalam container rlglab/minizero:latest
set -o pipefail
echo "[$(date +%T)] build mulai (MiniZero $(git -C /home/pclab212/project/MIni-Research/Rise_Project/minizero log -1 --format='%h %ad' --date=short))"
for g in tictactoe surakarta; do
  echo "[$(date +%T)] build $g ..."
  sg docker -c "docker run --rm --gpus all -u 1000:1000 -e HOME=/tmp -v /home/pclab212/project/MIni-Research/Rise_Project/minizero:/workspace -w /workspace rlglab/minizero:latest bash -c 'git config --global --add safe.directory /workspace; scripts/build.sh $g release'" 2>&1 | grep -E "^\[|error|Error|Built target|game type" 
  echo "[$(date +%T)] build $g selesai (exit ${PIPESTATUS[0]})"
done
ls -la /home/pclab212/project/MIni-Research/Rise_Project/minizero/build/*/minizero_* 2>/dev/null

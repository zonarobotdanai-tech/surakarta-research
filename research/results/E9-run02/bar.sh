#!/bin/bash
# Bar progres E9-run02 (hanya membaca; tidak mengganggu training).
MZ=/home/pclab212/project/MIni-Research/Rise_Project/minizero; TD=e9_asli_s2; ITER=300; R=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E9-run02
bar(){ python3 -c "f=max(0.0,min(1.0,$1)); n=int(f*50); print('█'*n+'░'*(50-n)+f' {100*f:5.1f}%')"; }
while true; do
  clear; echo "  TRAINING ROBOT (E9-run02, seed kedua): training penuh Surakarta 6x6 | aturan asli MiniZero | 3 blok, 50 simulasi, 200 langkah/iterasi"
  echo "  ──────────────────────────────────────────────────────────────────────────────────────"
  if [ -f $R/state ]; then
    read X START < $R/state
    it=$(ls $MZ/$TD/sgf 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1); it=${it:-1}
    g=$(grep -c '' $MZ/$TD/sgf/$it.sgf 2>/dev/null || echo 0)
    f=$(python3 -c "print((($it-1)+$g/2000)/$ITER)"); el=$(($(date +%s)-START))
    eta=$(python3 -c "import time;f=$f;print('menghitung...' if f<0.005 else time.strftime('%a %d %b %H:%M',time.localtime($(date +%s)+$el*(1-f)/f)))")
    echo; echo "  Total     : iterasi $it / $ITER"; echo -n "              "; bar $f
    echo; echo "  Iterasi ini: game $g / 2000"; echo -n "              "; bar $(python3 -c "print($g/2000)")
    echo; echo "  Berjalan  : $((el/3600)) j $(((el%3600)/60)) m   |   perkiraan selesai: $eta"
  else
    echo; echo "  Tidak ada training yang berjalan (selesai atau terhenti). Lihat log di bawah."
  fi
  echo; echo "  Loss per iterasi (5 terakhir; loss_value & loss_policy turun = network belajar):"
  [ -z "$(grep -m1 loss_value $R/train.log)" ] && echo "   belum ada: training network pertama terjadi setelah 2.000 game iterasi 1 selesai"
  awk -v S=200 -f /home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run01/summary.awk $R/train.log 2>/dev/null | tail -n 5
  echo; echo "  Log terakhir:"; tail -n 3 $R/progress.log 2>/dev/null | sed 's/^/   /'
  sleep 15
done

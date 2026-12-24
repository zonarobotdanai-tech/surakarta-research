#!/bin/bash
# Bar progres pilot aturan (membaca folder training MiniZero; tidak mengganggu training).
MZ=/home/pclab212/project/MIni-Research/Rise_Project/minizero; LOG=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run02/progress.log; STATE=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run02/state; ITER=20
bar(){ python3 -c "f=max(0.0,min(1.0,$1)); n=int(f*50); print('█'*n+'░'*(50-n)+f' {100*f:5.1f}%')"; }
while true; do
  clear; echo "  Pilot aturan sebelum E9: A = aturan asli, B = pengulangan dilarang (20 iterasi masing-masing)"
  echo "  ──────────────────────────────────────────────────────────────────────────"
  if [ -f $STATE ]; then
    read RID TD START < $STATE
    it=$(ls $MZ/$TD/sgf 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1); it=${it:-1}
    g=$(grep -c '' $MZ/$TD/sgf/$it.sgf 2>/dev/null || echo 0)
    k=$([ "$RID" = E8-run02 ] && echo 1 || echo 2)
    f=$(python3 -c "print((($it-1)+$g/2000)/$ITER)"); el=$(($(date +%s)-START))
    eta=$(python3 -c "import time;f=$f;print('menghitung...' if f<0.05 else time.strftime('%H:%M',time.localtime($(date +%s)+$el*(1-f)/f)))")
    echo; echo "  Pilot $k/2 : $RID ($TD)"
    echo; echo "  Iterasi   : $it / $ITER"; echo -n "              "; bar $f
    echo; echo "  Game      : $g / 2000"; echo -n "              "; bar $(python3 -c "print($g/2000)")
    echo; echo "  Berjalan  : $((el/3600)) j $(((el%3600)/60)) m   |   training pilot ini selesai sekitar: $eta"
  else
    echo; echo "  Tidak ada training yang berjalan."
  fi
  echo; echo "  Log terakhir:"; tail -n 6 $LOG | sed 's/^/   /'
  sleep 10
done

#!/bin/bash
# Tampilan bar progres E8 (dibaca dari folder training MiniZero dan progress.log; tidak mengganggu training).
MZ=/home/pclab212/project/MIni-Research/Rise_Project/minizero/e8_pilot
LOG=/home/pclab212/project/MIni-Research/Rise_Project/surakarta-research/research/results/E8-run01/progress.log
ITER=80
GAMES=2000
START=$(date -d "$(head -1 "$LOG" | sed 's/^\[\([0-9:]*\)\].*/\1/')" +%s 2>/dev/null || date +%s)

bar() {   # bar <bagian 0..1> <lebar>
    python3 -c "
f=max(0.0,min(1.0,$1)); w=$2; n=int(f*w)
print('█'*n + '░'*(w-n) + f' {100*f:5.1f}%')"
}

while true; do
    it=$(ls "$MZ/sgf" 2>/dev/null | sed 's/.sgf//' | sort -n | tail -1)
    it=${it:-1}
    g=$(grep -c '' "$MZ/sgf/$it.sgf" 2>/dev/null || echo 0)
    now=$(date +%s); el=$((now - START))
    frac=$(python3 -c "print(min(1.0,(($it-1)+$g/$GAMES)/$ITER))")
    eta=$(python3 -c "
import time
f=$frac
print('menghitung...' if f<0.003 else time.strftime('%H:%M', time.localtime($now+$el*(1-f)/f)) + ' (sisa ' + str(int($el*(1-f)/f/3600)) + ' j ' + str(int($el*(1-f)/f%3600/60)) + ' m)')")
    clear
    echo "  E8: pilot training Surakarta 6x6 (aturan K1, 3 blok, 50 simulasi)"
    echo "  ─────────────────────────────────────────────────────────────────"
    echo
    echo "  Total     : iterasi $it / $ITER"
    echo "              $(bar "$frac" 50)"
    echo
    echo "  Iterasi $it : game $g / $GAMES"
    echo "              $(bar "$g/$GAMES" 50)"
    echo
    echo "  Berjalan  : $((el / 3600)) j $(((el % 3600) / 60)) m"
    echo "  Selesai   : $eta"
    echo
    echo "  Iterasi terakhir yang selesai:"
    grep ">> iterasi" "$LOG" | tail -3 | sed 's/^  >> /   /'
    grep -q "E8 SELESAI" "$LOG" && { echo; echo "  ✅ E8 SELESAI"; }
    sleep 10
done

# Ringkasan per iterasi dari train.log MiniZero (dipakai bar2.sh)
/\[Iteration\] =/ && /\// {it=$0; sub(/.*=====/,"",it); sub(/^.*\] /,"",it); n++}
/Avg. Game Lengths/ {split($0,a,"] "); len=a[3]}
/Avg. Game Returns/ {split($0,a,"] "); ret=a[3]}
/nn step/ {split($0,a,"nn step "); split(a[2],b,","); step=b[1]+0}
/loss_policy/ {lp=$2} /accuracy_policy/ {ap=$2}
/loss_value/ {lv=$2; if (step%500==0) printf("   iterasi %2d: panjang game %5.1f ply | hasil %+.3f | loss_value %.3f | loss_policy %.3f | akurasi policy %.1f%%\n", step/500, len, ret, lv, lp, 100*ap)}

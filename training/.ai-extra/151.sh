P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new
cd src; for k in 1 2; do /usr/bin/time -f "%e초" bash -c "$PV $OPT python eval_answer.py before$k.json" > $N/before$k.txt 2>&1; done; P runs.py before1.json before2.json > $N/spread.txt 2>&1; ls > $N/ls.txt

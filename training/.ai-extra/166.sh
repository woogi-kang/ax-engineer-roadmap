P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new
for i in 1 2 3 4 5; do python3 tools/gen_responses.py 166-02 && cp tools/out/166-02.txt $N/166-02-$i.txt; done

P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new
for i in 1 2 3 4 5; do P tools/gen_responses.py 169-04; cp tools/out/169-04.txt $N/169-04-$i.txt; done

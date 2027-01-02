P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new
P tools/gen_outputs.py; cp tools/out/210-0*.txt $N/

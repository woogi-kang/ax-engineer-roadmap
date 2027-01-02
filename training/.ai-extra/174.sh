P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new
P tools/gen_responses.py 174-02; cp tools/out/174-0[12].txt $N/; cd src; OLLAMA_HOST=127.0.0.1:11999 P fallback.py > $N/off.txt 2>&1; echo "exit $?" >> $N/off.txt

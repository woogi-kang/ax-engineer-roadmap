P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new
P tools/gen_responses.py >/dev/null 2>&1; cd src
python3 - <<Q
import re;t=open("rag_chain.py").read();t=re.sub(r"(init_chat_model\([^)]*)\)",r"\1, num_predict=500)",t,1);open("x.py","w").write(t)
Q
P x.py 2>&1 | grep -v Download > $N/x.txt; cat store.py > $N/store.txt
python3 - <<Q
t=open("store.py").read()
open("y.py","w").write(t.split('if __name__')[0]+'''
import uuid
from load import load_docs
''' if False else t)
Q
docker exec vdb psql -U postgres -c "SELECT count(*) FROM lc_chunks" > $N/count.txt

P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new
uv run --quiet --no-project --with mcp==2.4.0 python -c "import mcp"; python3 tools/gen_responses.py 167-11 167-12 167-13; cp tools/out/167-1[123].txt $N/

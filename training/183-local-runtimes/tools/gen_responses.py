"""183강의 터미널 출력을 실제로 받아요. 결과는 tools/out/183-NN.txt에 담겨요. 실행: python3 tools/gen_responses.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import HOST, Capture  # noqa: E402

c = Capture(__file__)
SRC = str(c.here.parent / "src")
M = "qwen3:4b-instruct-2507-q4_K_M"
c.sh("183-01", f"ollama run {M} '월요일에 가도 되나요?'")
c.sh("183-02", "ollama create cafe-guide -f Modelfile", cwd=SRC, last=3)
c.sh("183-03", "ollama run cafe-guide '월요일에 가도 되나요?'")
c.sh("183-04", "ollama show cafe-guide")
c.sh("183-05", "ollama ls", keep=["NAME", "cafe-guide", M])
CURL = "curl -s http://localhost:11434/v1/chat/completions -H 'Content-Type: application/json' -d @ask.json"
c.sh("183-06", CURL + " | python3 -m json.tool --no-ensure-ascii", cwd=SRC)
c.sh("183-07", "curl -s http://localhost:11434/v1/models | python3 -c \"import json,sys; [print(m['id']) for m in json.load(sys.stdin)['data'] if 'cafe' in m['id'] or '4b' in m['id']]\"")
c.sh("183-08", "curl -sS http://localhost:1234/v1/models")
(c.here / "bad.Modelfile").write_text("FORM qwen3:4b\n", encoding="utf-8")
c.sh("183-09", "ollama create bad-guide -f bad.Modelfile", cwd=str(c.here), last=1)
(c.here / "bad.Modelfile").unlink()
c.sh("183-10", "curl -s http://localhost:11434/v1/chat/completions -H 'Content-Type: application/json' -d '{\"model\": \"cafe-giude\", \"messages\": [{\"role\": \"user\", \"content\": \"안녕\"}]}'")

# 같은 정보를 질문마다 붙이기, 안내에 없는 것 묻기, 고친 Modelfile을 다시 만들기 전과 후
INFO = "우리 카페는 화요일부터 일요일까지 오전 10시부터 오후 8시까지 열고 월요일은 쉬어요. 주차는 가게 앞 두 대예요. "
c.sh("183-11", f"ollama run {M} '{INFO}월요일에 가도 되나요? 한 문장으로 답해 주세요.'")
c.sh("183-12", "ollama run cafe-guide '주차할 수 있나요?'")
c.sh("183-13", "ollama run cafe-guide '와이파이 비밀번호가 뭐예요?'")
edited = (Path(SRC) / "Modelfile").read_text(encoding="utf-8").replace("화요일부터 일요일", "수요일부터 월요일").replace("월요일은 쉬어요", "화요일은 쉬어요")
(c.here / "edited.Modelfile").write_text(edited, encoding="utf-8")
c.sh("183-14", "ollama run cafe-guide '화요일에 가도 되나요?'")
c.raw("ollama create cafe-guide -f edited.Modelfile", cwd=str(c.here))
c.sh("183-15", "ollama run cafe-guide '화요일에 가도 되나요?'")
(c.here / "edited.Modelfile").unlink()
c.raw("ollama create cafe-guide -f Modelfile", cwd=SRC)
code = (Path(SRC) / "ask.py").read_text(encoding="utf-8").replace("localhost:11434", HOST)
c.sh("183-16", "uv run --no-project --python 3.13 --with openai==3.76.1 python -", stdin=code)
# 서버가 꺼진 주소로 물으면 json.tool은 읽을 것이 없어요. 저장소의 .python-version을 피하려고 --no-project를 붙여요.
c.sh("183-17", "curl -s http://localhost:1234/v1/chat/completions -H 'Content-Type: application/json' -d @ask.json | uv run --no-project --python 3.13 python -m json.tool --no-ensure-ascii", cwd=SRC)

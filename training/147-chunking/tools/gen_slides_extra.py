"""147강 슬라이드에만 쓰는 출력을 실제로 받아요. README에 넣는 출력은 gen_responses.py가 받아요.

    uv run --with ollama tools/gen_slides_extra.py

    147-02  uv run src/chunks.py (모델을 호출하지 않아요)
    147-03  파일 하나를 벡터 하나로 바꾸기: 송장 번호 질문과 여섯 파일의 점수, shipping.md 문단 세 개의 점수
    147-04  조각 크기 20, 60, 120, 300자 (겹침 없이)와 문단: 조각 수와 송장 번호 질문의 1등 조각
    147-05  꼬리표 쓰기: 각인 상품 반품 질문은 1~3등 조각을 꼬리표와 함께 출력하고, 니켈 질문은 allergy.md 조각에서만 찾기
    147-06  compare.py에서 1등이 된 두 조각을 하나씩 붙여 대화 모델에게 묻기
    147-07  줄 끝이 \\r\\n인 파일을 split_paragraphs()로 자르기. read_text()가 줄 끝을 \\n으로 바꿔 읽어서
            똑같이 3개로 나뉘었어요. 슬라이드에는 쓰지 않아요.

이미 있는 파일은 덮어쓰지 않아요. 다시 받으려면 그 파일을 지우고 실행해요.
"""

import ast
import math
import subprocess
import sys
from pathlib import Path

import ollama

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(SRC))
from chunks import MANUAL, split_fixed, split_paragraphs  # noqa: E402

# compare.py는 import하면 바로 실행돼서, cosine()과 변수 두 개만 꺼내 써요.
ns = {"math": math}
for node in ast.parse((SRC / "compare.py").read_text(encoding="utf-8")).body:
    if isinstance(node, ast.FunctionDef) and node.name == "cosine" or isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("EMBED_MODEL", "QUESTION"):
        exec(compile(ast.Module([node], []), "compare.py", "exec"), ns)
cosine, EMBED_MODEL, QUESTION = ns["cosine"], ns["EMBED_MODEL"], ns["QUESTION"]


def save(case_id: str, text: str) -> None:
    path = OUT / f"{case_id}.txt"
    if path.exists():
        print("이미 있어서 건너뛰어요:", case_id)
        return
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def embed(texts):
    return ollama.embed(model=EMBED_MODEL, input=texts).embeddings


if not (OUT / "147-02.txt").exists():
    done = subprocess.run([sys.executable, "chunks.py"], capture_output=True, text=True, cwd=SRC)
    save("147-02", done.stdout + done.stderr)

files = sorted(MANUAL.glob("*.md"))
paras = []
for path in files:
    paras += split_paragraphs(path)

if not (OUT / "147-03.txt").exists():
    q = embed([QUESTION])[0]
    whole = [p.read_text(encoding="utf-8") for p in files]
    wv = embed(whole)
    out = [f"질문: {QUESTION}", "== 파일 하나에 벡터 하나 =="]
    for sc, name in sorted(((cosine(q, v), p.name) for v, p in zip(wv, files)), reverse=True):
        out.append(f"  {sc:.3f}  {name}")
    shipping = [c for c in paras if c["source"] == "shipping.md"]
    sv = embed([c["content"] for c in shipping])
    out.append("== shipping.md를 문단 셋으로 ==")
    for c, v in zip(shipping, sv):
        out.append(f"  {cosine(q, v):.3f}  shipping.md {c['no']}: {c['content'][:24]}…")
    save("147-03", "\n".join(out))

if not (OUT / "147-04.txt").exists():
    q = embed([QUESTION])[0]
    out = [f"질문: {QUESTION}"]
    for size in (20, 60, 120, 300):
        pieces = []
        for path in files:
            pieces += split_fixed(path.read_text(encoding="utf-8"), size, 0)
        vs = embed(pieces)
        sc, piece = max((cosine(q, v), p) for v, p in zip(vs, pieces))
        out.append(f"{size}자씩: 조각 {len(pieces)}개, 1등 ({sc:.3f}) {piece!r}")
    vs = embed([c["content"] for c in paras])
    sc, piece = max((cosine(q, v), c["content"]) for v, c in zip(vs, paras))
    out.append(f"문단: 조각 {len(paras)}개, 1등 ({sc:.3f}) {piece!r}")
    save("147-04", "\n".join(out))

if not (OUT / "147-05.txt").exists():
    vs = embed([c["content"] for c in paras])
    out = []
    q1 = "각인한 것도 반품돼요?"
    qv = embed([q1])[0]
    top = sorted(((cosine(qv, v), c) for v, c in zip(vs, paras)), key=lambda x: x[0], reverse=True)[:3]
    out.append(f"질문: {q1}")
    for sc, c in top:
        out.append(f"  {sc:.3f}  [{c['source']} · {c['title']} · {c['no']}] {c['content'][:22]}…")
    q2 = "니켈 안 들어간 상품 있어요?"
    qv = embed([q2])[0]
    out.append("")
    out.append(f"질문: {q2}")
    out.append("== 전체에서 ==")
    for sc, c in sorted(((cosine(qv, v), c) for v, c in zip(vs, paras)), key=lambda x: x[0], reverse=True)[:3]:
        out.append(f"  {sc:.3f}  [{c['source']} · {c['no']}] {c['content'][:22]}…")
    out.append("== source가 allergy.md인 조각만 ==")
    only = [(v, c) for v, c in zip(vs, paras) if c["source"] == "allergy.md"]
    for sc, c in sorted(((cosine(qv, v), c) for v, c in only), key=lambda x: x[0], reverse=True):
        out.append(f"  {sc:.3f}  [{c['source']} · {c['no']}] {c['content'][:22]}…")
    save("147-05", "\n".join(out))

# 147-06  compare.py에서 1등이 된 두 조각을 하나씩 붙여 대화 모델에게 묻기 (temperature 0, seed 7)
if not (OUT / "147-06.txt").exists():
    CHAT = "qwen3:4b-instruct-2507-q4_K_M"
    fixed_top = split_fixed((MANUAL / "shipping.md").read_text(encoding="utf-8"), 60, 0)[0]
    para_top = next(c["content"] for c in paras if c["source"] == "shipping.md" and c["no"] == 1)
    out = []
    for name, piece in (("60자 조각", fixed_top), ("문단 조각", para_top)):
        prompt = f"아래 자료만 보고 고객 질문에 답해 주세요. 자료에 없으면 모른다고 답해요.\n\n<context>\n{piece}\n</context>\n\n질문: {QUESTION}"
        r = ollama.chat(model=CHAT, messages=[{"role": "user", "content": prompt}], options={"temperature": 0, "seed": 7})
        out.append(f"== {name}을 붙였을 때 ==\n답: {r.message.content.strip()}")
    save("147-06", "\n\n".join(out))

# 147-07  줄 끝이 \r\n인 파일(Windows에서 만든 파일처럼)을 split_paragraphs()로 자르기 (모델을 호출하지 않아요)
if not (OUT / "147-07.txt").exists():
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        crlf = Path(tmp) / "shipping.md"
        crlf.write_bytes((MANUAL / "shipping.md").read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))
        chunks = split_paragraphs(crlf)
        text = crlf.read_text(encoding="utf-8")
        out = [f"'\\n\\n' in text: {chr(10) * 2 in text}", f"조각 수: {len(chunks)}"]
        good = text.replace("\r\n", "\n")
        crlf.write_text(good, encoding="utf-8")
        out.append(f"replace 뒤 조각 수: {len(split_paragraphs(crlf))}")
    save("147-07", "\n".join(out))

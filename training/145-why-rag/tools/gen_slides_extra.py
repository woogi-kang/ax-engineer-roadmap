"""145강 슬라이드에만 쓰는 출력을 실제로 받아요. README에 넣을 결과(gen_responses.py)와 따로예요.

    uv run --with ollama tools/gen_slides_extra.py

    145-03  운영 시간 질문: 그냥 묻기와 매뉴얼 통째로 붙이기 (src/common.py의 ask())
    145-04  낱말 검색 1등 파일(points.md) 하나만 붙여 묻기
    145-05  매뉴얼 여섯 파일을 열 벌 이어 붙여 묻기 (컨텍스트 창 4096을 넘길 때)
    145-06  낱말 검색 파일을 keyword.py로 지었을 때의 ImportError (/tmp/rag에서 실행, uv run src/keyword.py와 같은 출력)

있는 파일은 덮지 않아요. 다시 받으려면 그 파일을 지우고 돌려요.
"""

import sys

import ollama
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from common import MODEL, ask, load_manual  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    path = OUT / f"{case_id}.txt"
    if path.exists():
        print("있어서 건너뜀", case_id)
        return
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def block(q: str, answer: str, tokens: int) -> str:
    return f"질문: {q}\n답: {answer}\n[읽은 토큰 {tokens}]\n"


manual = load_manual()
everything = "\n\n".join(manual.values())


def stuffed(text: str, q: str) -> str:
    return f"""아래 매뉴얼만 보고 고객 질문에 답해 주세요. 매뉴얼에 없으면 모른다고 답해요.

<manual>
{text}
</manual>

질문: {q}"""


HQ = "평일에는 몇 시부터 몇 시까지 문을 열어요?"
if not (OUT / "145-03.txt").exists():
    a1, t1 = ask(f"우리 문구 고객 질문에 답해 주세요.\n질문: {HQ}")
    a2, t2 = ask(stuffed(everything, HQ))
    save("145-03", "# 그냥 묻기\n" + block(HQ, a1, t1) + "\n# 통째로 붙이기\n" + block(HQ, a2, t2))

BQ = "생일인 달에 할인이 있나요?"
if not (OUT / "145-04.txt").exists():
    a, t = ask(stuffed(manual["points.md"], BQ))
    save("145-04", "# points.md 하나만 붙이기\n" + block(BQ, a, t))

if not (OUT / "145-05.txt").exists():
    ten = "\n\n".join([everything] * 10)
    head = f"# 여섯 파일을 열 벌 이어 붙이기 ({len(ten)}자)\n"
    try:
        # 그래픽 메모리가 큰 컴퓨터는 기본 창이 4096보다 커서, 수강생의 기본값으로 맞춰 보내요
        r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": stuffed(ten, BQ)}],
                        options={"temperature": 0, "seed": 7, "num_ctx": 4096})
        save("145-05", head + block(BQ, r.message.content.strip(), r.prompt_eval_count))
    except ollama.ResponseError as err:
        save("145-05", head + f"ollama._types.ResponseError: {err.error} (status code: {err.status_code})")

# 145-06  파일 이름을 keyword.py로 지었을 때 (모델을 호출하지 않아요). /tmp/rag에 src와 data를 복사해 실행해요.
if not (OUT / "145-06.txt").exists():
    import shutil
    import subprocess

    demo = Path("/tmp/rag")
    shutil.rmtree(demo, ignore_errors=True)
    shutil.copytree(HERE.parent / "data", demo / "data")
    (demo / "src").mkdir()
    shutil.copy(HERE.parent / "src" / "common.py", demo / "src" / "common.py")
    shutil.copy(HERE.parent / "src" / "keyword_search.py", demo / "src" / "keyword.py")
    done = subprocess.run([sys.executable, "src/keyword.py"], capture_output=True, text=True, cwd=demo)
    save("145-06", (done.stdout + done.stderr).strip())

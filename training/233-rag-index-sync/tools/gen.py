"""Generates every slide of "문서가 바뀔 때 색인 맞추기" (RAG 9강) and slides/deck.json.

Story: the return period went from 14 days to 7, the document was fixed, and the bot still says 14: it reads the index, not the file.
Part 2 compares the source with the index (hash and header) and embeds only text that is new. Part 3 makes the change in one transaction and
stops on an empty folder or a second run. Part 4 filters by role and date inside the search. Part 5 changes the embedding model without
mixing vectors. Part 6 checks the index and the answers, and says what a company adds.

Real output: tools/demo.py (tools/out/*.txt). Code is read from start/ and project/.
Roles: source blue, index purple, right green, limit orange, wrong red.
Usage: python3 tools/gen.py slides
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa: E402,F403
import llmdeck  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
llmdeck.RC = "#3F5873"
d = Deck(sys.argv[1], "문서가 바뀔 때 색인 맞추기", subject="RAG", n=9, created="2026-12-31T06:00:00Z")
SRC, IDX, OK, LIM, BAD = BL, PUR, GR, OR, RED
FOLDER = "shop-help"
ORDER = ["cover", "toc", "stale", "rows", "five", "map", "header", "hash", "planc", "plano", "fields", "reuse", "bars", "again", "stopeach", "together", "outside",
         "empty", "lock", "leak", "where", "late", "login", "date", "dup", "hnsw", "mix", "swap", "check", "evals", "when", "work", "choose", "trouble", "recap", "cheatsheet"]


def S(path, start=None, n=None, dedent=0):
    return src(HERE, path, start, n, dedent)


def L(name):
    return out_lines(HERE, name)


def cmd(name):
    return L(name)[0].removeprefix("$ ")


def rows(name, kind="out", upto=None):
    """The command and what it printed."""
    return [("cmd", cmd(name))] + [(kind, l) for l in L(name)[1:upto]]


def need(name, text):
    """text must be in the saved output: the slide quotes it."""
    assert any(text in l for l in L(name)), (name, text)
    return text


# =====================================================================================================================
art = [T(1010, 236, "반품 기한", 34, "#DDE2EC", attrs=rise(1))]
for k, (nm, v, col, at) in enumerate((("원본 문서", "7일", SRC, rise(1)), ("색인", "14일", IDX, rise(2)), ("봇의 답", "14일", BAD, rise(3)))):
    y = 304 + k * 160
    art += [plate(1010, y, 300, 120, col, None, 14, at, cell(nm, 36, "#FFFFFF")), T(1352, y + 14, v, 64, "#F6F5F1", attrs=at)]
d.cover(["문서가 바뀔 때", "색인 맞추기"], ["고친 규정이 봇의 답에", "바로 나오게 해요"], art,
        "문서를 고치면 봇이 읽는 색인도 함께 고쳐야 해요. 우리 문구는 반품 기한을 14일에서 7일로 줄이고 안내 문서도 고쳤지만, 봇은 계속 14일이라고 답했어요. 이 문제를 직접 만들어 보고, 바뀐 만큼만 색인을 고치는 프로그램을 만들어요. 중간에 꺼지거나 두 번 실행돼도 괜찮게 하고, 볼 권한이 없는 문서를 검색에서 빼고, 임베딩 모델을 바꾸는 순서까지 다뤄요.")

# =====================================================================================================================
E1 = "1. 옛 규정으로 답하는 봇"
o = d.page("stale", E1, "문서는 7일인데 봇은 14일이라고 답해요")
t = Term(96, 200, 1728, rows("stale_doc"), 28, "터미널 · 고친 문서", sid="stale")
t2 = Term(96, 200 + t.h + 26, 1728, rows("stale_answer"), 28, "터미널 · 고객이 물어봤을 때", sid="stale", attrs=rise(2))
o += [t.html(), t.ring(1, 1, "7일", SRC), t2.html(), t2.ring(3, t2.find("답:"), "14일", BAD), t2.under(4, t2.find("출처:"), "refund.md#1", LIM)]
y = 200 + t.h + t2.h + 76
for k, (h, v, b_, col) in enumerate((("담당자가 고친 문서", "7일", "반품 배송비 3,000원은 고객이 내요", SRC), ("봇의 답", "14일", "11월까지 쓰던 규정이에요", BAD), ("답에 적힌 출처", "맞음", "고친 문서의 이름이 그대로 나와요", LIM))):
    x = 96 + k * 588
    at = rise((1, 3, 4)[k])
    o += [T(x, y, h, 30, SUB, attrs=at), T(x, y + 44, v, 76, col, attrs=at), T(x, y + 156, b_, 29, INK, 560, attrs=at, weight=400)]
d.save("stale", o, "봇은 12월에 없앤 규정으로 답하고 있어요. 우리 문구는 12월부터 반품 기한을 14일에서 7일로 줄였고, 담당자는 refund.md를 그날 고쳤어요. 그런데 봇에게 물어보면 여전히 14일이라고 답해요. 출처에는 고친 문서의 이름이 적혀 있어서, 5강에서 배운 출처 확인만으로는 틀린 줄 알 수 없어요. 상담팀은 봇의 답을 믿은 고객의 반품을 하나씩 처리해야 했어요. 답은 qwen3 4B 모델이 실제로 한 답이고, 문장은 컴퓨터마다 조금 다를 수 있어요.", part=("p1", "옛 규정으로 답하는 봇"))

o = d.page("rows", E1, "봇은 문서 파일을 읽지 않고 색인을 읽어요")
t = Term(96, 200, 1100, [("cmd2", l) for l in ["SELECT doc, no, left(content, 24) AS content", "FROM help_chunks WHERE doc = 'refund.md' ORDER BY no;"]] + [("out", l) for l in L("stale_rows")[1:]], 24, "psql · 색인에 저장된 조각", sid="rows")
o += [t.html(), t.ring(1, t.find("14일"), "14일", BAD)]
o.append(sides(1250, 214, 574, [("색인은 저장해 둔 사본이에요", "4강의 store.py처럼 한 번 만들면, 문서를 고쳐도 저절로 바뀌지 않아요.", IDX, 1), ("색인과 인덱스", "색인은 조각과 벡터를 저장한 테이블 전체예요. 4강에서 만든 HNSW는 HNSW 인덱스라고 부를게요.", SUB, 2)], 40, 32))
y = 200 + t.h + 70
for k, (nm, sub, col, at) in enumerate((("refund.md", "12월에 7일로 고침", SRC, 3), ("help_chunks", "11월에 넣은 14일", IDX, 3), ("모델", "넘겨받은 14일로 답함", BAD, 3))):
    x = 96 + k * 620
    o.append(nbox(x, y, 400, 130, nm, col, sub, at, fs=32, mono=k < 2))
o += [arrow(516, y + 65, 696, y + 65, BAD, 4, dash=True), label(606, y + 25, "반영 안 됨", BAD, 4, 26, False), arrow(1136, y + 65, 1316, y + 65, SUB, 3), label(1226, y + 25, "검색", SUB, 3, 26, False)]
o.append(caption(y + 170, "문서를 고칠 때마다 색인도 같게 만드는 일을 동기화라고 해요.", 5))
d.save("rows", o, "봇이 읽는 것은 문서 파일이 아니에요. 색인 테이블을 열어 보면 refund.md의 첫 조각에 14일이 그대로 있어요. 4강에서 만든 store.py는 문서를 조각으로 나누고 임베딩해서 한 번 저장했어요. 그 뒤에 문서를 고쳐도 색인을 고치는 프로그램이 없으니 옛 내용이 계속 남아요. 검색은 이 옛 조각을 찾아서 모델에게 넘기고, 모델은 넘겨받은 대로 답해요. 이 강의에서 색인은 검색하려고 저장한 조각과 벡터를 말해요. 4강의 HNSW는 색인을 빨리 찾게 해 주는 것이라 HNSW 인덱스라고 구분해서 부를게요.")

o = d.page("five", E1, "평가 문제 7개 중 5개를 틀렸어요")
EV = "eval_before"
need(EV, "2/7")
FV = [("산 물건 며칠 안에 반품할 수 있어요?", need(EV, "14일 안에 반품"), "고치기 전의 조각이 남아 있어요"), ("반품 배송비 얼마예요?", need(EV, "반품 배송비는 무료"), "고치기 전의 조각이 남아 있어요"),
      ("배송비 얼마예요?", need(EV, "50,000원 이상이면 무료"), "2027년 2월부터 적용할 문서예요"), ("행사 상품은 며칠 안에 교환해요?", need(EV, "30일 안에 교환"), "끝난 행사의 문서가 남아 있어요"),
      ("반품을 자주 하면 어떻게 되나요?", need(EV, "관리자 화면에 자동으로 표시"), "관리자만 보는 문서예요")]
o += [T(96, 208, "고객의 질문", 28, SUB), T(720, 208, "봇의 답", 28, SUB), T(1250, 208, "틀린 이유", 28, SUB), line(96, 254, 1728)]
for k, (q, a, w_) in enumerate(FV):  # the questions are there from the start
    y = 278 + k * 108
    o += [T(96, y, q, 31, INK), T(720, y, f"“{a}…”", 30, BAD, attrs=rise(1 + k)), T(1250, y, w_, 30, INK, attrs=rise(1 + k), weight=400), line(96, y + 76, 1728) if k < 4 else ""]
o.append(caption(850, "문서를 고치거나 지운 것뿐 아니라, 시행일과 볼 권한도 검색에 반영해야 해요.", 6))
d.save("five", o, "같은 색인으로 평가 문제 일곱 개를 풀었더니 다섯 개가 틀렸어요. 앞의 두 개는 문서를 고쳤는데 색인에 옛 조각이 남아서 틀렸어요. 세 번째는 2027년 2월부터 받을 배송비를 지금 배송비라고 답했어요. 담당자가 새 규정을 미리 올려 뒀기 때문이에요. 네 번째는 이미 끝난 가을 행사의 교환 기한이고, 마지막은 관리자만 봐야 하는 반품 악용 기준이에요. 고객에게 알리지 않기로 한 내용이 답에 나왔어요. 봇의 답은 앞부분만 따옴표로 옮겼어요. 7강에서 만든 평가셋처럼 질문마다 답에 있어야 할 글자와 있으면 안 되는 글자를 적어 두고 확인했어요.")

o = d.page("map", E1, "오늘 만들 동기화의 순서")
MP = [("비교하기", "plan.py", "원본과 색인을 네 묶음으로 나눠요", "2파트", SRC), ("임베딩하기", "sync.py", "글이 달라진 조각만 벡터로 바꿔요", "2파트", SRC), ("한 번에 저장하기", "sync.py", "중간에 꺼지면 모두 취소해요", "3파트", IDX),
      ("거르고 찾기", "search.py", "역할, 시행일, 모델이 맞는 조각만", "4, 5파트", IDX), ("확인하기", "check.py", "원본과 다른 조각이 없는지 봐요", "6파트", OK)]
for k, (h, f_, b_, p_, col) in enumerate(MP):
    y = 210 + k * 146
    o += [badge(96, y + 22, k + 1, col, None, 64), T(200, y + 10, h, 40, col, attrs=rise(1 + k) if k else ""), T(200, y + 72, f_, 26, SUB, mono=True, attrs=rise(1 + k) if k else ""),
          T(680, y + 26, b_, 34, INK, attrs=rise(1 + k) if k else "", weight=400), T(1660, y + 28, p_, 28, SUB, attrs=rise(1 + k) if k else "")]
    if k < 4:
        o.append(line(200, y + 126, 1624))
o.append(why("모두 지우고 다시 넣으면 문단 하나를 고칠 때마다 문서 전체를 임베딩해야 해요."))
d.save("map", o, "동기화는 다섯 단계로 만들어요. 먼저 원본과 색인을 비교해서 무엇이 달라졌는지 알아내고, 글이 달라진 조각만 임베딩해요. 그다음 지우기와 저장하기를 한 번에 처리해요. 검색할 때는 이 사용자가 오늘 볼 수 있는 조각 안에서만 찾고, 마지막으로 색인이 원본과 같은지 검사해요. 색인을 모두 지우고 다시 만들어도 옛 규정은 사라지지만, 문서가 많아지면 고칠 때마다 전체를 임베딩하는 시간과 요금이 들어요. 얼마나 차이가 나는지는 두 번째 파트에서 재요.")

# =====================================================================================================================
E2 = "2. 원본과 색인 비교하기"
o = d.page("header", E2, "문서 머리말에 공개 범위와 시행일을 적어요")
MD = S("project/docs/shipping.md").split("\n")
md_x = [l[:30] + "…" if len(l) > 34 else l for l in MD[:7]]
c = Code(96, 200, 860, "\n".join(md_x) + "\n\n…", "docs/shipping.md", "md", 30, FOLDER)
o += [c.html(), c.box(1, 2, "공개 범위: 고객", SRC), c.box(2, 3, "시행일: 2025-03-01", SRC), c.box(2, 4, "종료일: 2027-01-31", SRC)]
FL = [("doc, no", "파일 이름과 문단 번호", "shipping.md, 1", None), ("title", "문서 제목", "배송 안내", None), ("scope", "공개 범위", "고객", 1), ("starts_on, ends_on", "시행일과 종료일", "2025-03-01 ~ 2027-01-31", 2), ("content", "문단의 글", "상품 금액이 …", None), ("hash", "글의 해시", "글을 64글자로 바꾼 값", None)]
o += [T(1010, 208, "조각마다 붙는 값", 32, IDX)]
for k, (n_, m_, v_, at) in enumerate(FL):
    y = 268 + k * 92
    o += [T(1010, y, n_, 27, SRC if at else INK, mono=True), T(1010, y + 40, m_, 25, SUB, weight=400), T(1380, y + 16, v_, 27, SRC if at else INK, attrs=rise(at) if at else ""), line(1010, y + 84, 814)]
o.append(caption(858, "머리말에 공개 범위가 없으면 오류를 내고 멈춰요. 빠진 값을 고객으로 채우면 직원용 문서가 공개될 수 있어요.", 3))
d.save("header", o, "문서마다 맨 위에 공개 범위와 시행일을 적어 둬요. 3강에서는 파일 이름과 제목, 번호를 조각에 붙였는데, 이번에는 이 값들도 함께 붙여요. source.py가 문단을 하나씩 조각으로 만들면서 머리말의 값을 조각마다 넣어요. 종료일은 있을 때만 적어요. 공개 범위를 빠뜨린 문서가 있으면 기본값을 채우지 않고 멈춰요. 고객이라고 채웠는데 상담팀만 봐야 하는 문서였다면, 직원용 내용이 고객에게 나가요. 이름을 잘못 적었을 때도 파일 이름을 알려 주고 멈춰요. 회사에서는 이 값을 문서 관리 시스템에서 가져오는 경우가 많아요.", part=("p2", "원본과 색인 비교하기"))

o = d.page("hash", E2, "글이 달라졌는지는 해시로 확인해요")
c = Code(96, 200, 1728, 'from hashlib import sha256\n\nfor text in ("14일 안에 반품할 수 있어요", "7일 안에 반품할 수 있어요", "14일 안에 반품할 수 있어요"):\n    print(sha256(text.encode()).hexdigest()[:24], text)', "해시 비교해 보기", "py", 27, FOLDER)
H = L("hash")[1:]
h1, h2 = H[0].split(" ")[0], H[1].split(" ")[0]
assert H[2].split(" ")[0] == h1 and h1 != h2
t = Term(96, 200 + c.h + 28, 1728, [("out", H[0]), ("out", H[1]), ("out", H[2])], 30, "출력", sid="hash", attrs=rise(1))
o += [c.html(), c.under(1, 3, "sha256(text.encode()).hexdigest()", SRC), t.html(), t.mark(2, 0, h1, OK), t.mark(2, 2, h1, OK), t.mark(3, 1, h2, BAD)]
o.append(sides(96, 200 + c.h + t.h + 80, 820, [("글이 같으면 해시도 같아요", "첫 줄과 셋째 줄은 같은 글이라 해시가 똑같아요.", OK, 2)], 40, 32))
o.append(sides(980, 200 + c.h + t.h + 80, 844, [("조금만 달라도 다른 값이에요", "14일을 7일로 고치면 앞부분부터 모두 달라져요.", BAD, 3)], 40, 32))
o.append(caption(905, "긴 글을 통째로 비교하지 않고 64글자 해시만 색인에 저장해 두면 돼요.", 4))
d.save("hash", o, "해시는 글을 정해진 길이의 값으로 바꾼 거예요. 같은 글을 넣으면 언제나 같은 값이 나오고, 한 글자만 바꿔도 전혀 다른 값이 나와요. 화면에서는 길어서 앞의 24글자만 출력했는데, SHA-256 해시의 전체 길이는 64글자예요. 조각을 저장할 때 해시도 함께 저장해 두면, 다음에 원본의 해시를 계산해서 값이 같은지만 보면 돼요. 비밀번호를 저장할 때 쓴 Argon2도 해시지만, 그쪽은 일부러 느리게 만든 것이라 글을 비교하는 데는 쓰지 않아요.")

o = d.page("planc", E2, "원본과 색인을 네 묶음으로 나누기")
c = Code(96, 200, 1080, S("project/plan.py", "def make_plan", 13), "plan.py", "py", 26, FOLDER)
o += [c.html(), c.lsp(1, 4, 2), c.lsp(2, 6, 2), c.lsp(3, 8, 2), c.lsp(4, 10, 1), lspot_off(5)]
G4 = [("새것", "원본에만 있어요", "임베딩하고 저장", SRC, 1), ("바뀐 것", "해시나 머리말이 달라요", "색인을 고치기", LIM, 2), ("그대로", "모두 같아요", "건너뛰기", OK, 3), ("지워진 것", "색인에만 있어요", "색인에서 지우기", BAD, 4)]
for k, (h, b_, a_, col, at) in enumerate(G4):
    y = 206 + k * 150
    o += [plate(1240, y, 200, 116, col, None, 14, rise(at), cell(h, 32, "#FFFFFF")), T(1470, y + 10, b_, 29, INK, attrs=rise(at)), T(1470, y + 58, a_, 29, col, attrs=rise(at))]
o.append(caption(860, "source와 index는 모두 {(문서, 번호): 조각} 모양의 딕셔너리예요. 같은 키로 두 쪽을 찾아 비교해요.", 5))
d.save("planc", o, "두 딕셔너리를 비교해서 할 일을 정해요. 키는 문서 이름과 문단 번호이고 값은 조각이에요. 원본의 조각을 하나씩 꺼내서 색인에 없으면 새것, 있는데 값이 다르면 바뀐 것, 모두 같으면 그대로예요. 마지막 줄은 반대로 색인을 돌면서 원본에 없는 키를 찾아요. 이 줄을 빠뜨리는 경우가 많아요. 그러면 문서를 지워도 색인에는 계속 남아서, 끝난 행사를 안내하는 문제가 생겨요. 데이터베이스가 없어도 실행되는 함수라서 테스트하기도 쉬워요.")

o = d.page("plano", E2, "문서 세 개를 바꾼 뒤 비교한 결과")
t = Term(96, 200, 900, rows("plan"), 28, "터미널 · " + FOLDER, sid="plano")
o += [t.html(), t.rows_band(1, 2, 3, SRC), t.rows_band(2, 4, 7, LIM), t.rows_band(3, 8, 9, BAD)]
o.append(sides(1060, 214, 764, [("선물 포장 문서를 추가했어요", "두 문단이 새것으로 나와요.", SRC, 1), ("반품 문서의 시행일과 첫 문단을 고쳤어요", "시행일은 네 조각에 모두 붙는 값이라서 네 개가 바뀐 것으로 나와요. 글이 달라진 조각은 첫 번째 하나예요.", LIM, 2), ("끝난 행사 문서를 지웠어요", "색인에만 남은 조각 두 개를 찾아냈어요.", BAD, 3)], 40, 32))
o.append(caption(860, "plan.py는 색인을 고치지 않고 비교만 해요. 동기화하기 전에 무엇이 바뀔지 미리 볼 수 있어요.", 4))
d.save("plano", o, "문서 세 개를 바꾸고 비교한 결과예요. 새 문서 gift-wrap.md의 두 문단은 새것이고, 지운 autumn-event.md의 두 조각은 지워진 것이에요. refund.md는 첫 문단의 글만 고쳤는데 네 조각이 모두 바뀐 것으로 나왔어요. 시행일도 함께 고쳤고, 시행일은 조각마다 저장하는 값이기 때문이에요. 그렇다고 네 조각을 모두 임베딩할 필요는 없는데, 그 방법은 두 장 뒤에서 봐요. plan.py는 비교만 하고 색인을 바꾸지 않으니, 실제 데이터를 고치기 전에 먼저 실행해 보기 좋아요.")

o = d.page("fields", E2, "해시만 비교하면 권한이 바뀐 것을 놓쳐요")
c = Code(96, 200, 1728, S("project/plan.py", "FIELDS =", 1), "plan.py", "py", 28, FOLDER)
y = 200 + c.h + 30
o += [c.html(), T(96, y, "선물 포장 문서의 공개 범위를 고객에서 상담팀으로 바꿨을 때", 32, INK)]
t = Term(96, y + 60, 844, [("dim", "해시만 비교하기"), ("err", L("fields_hash")[1])], 25, "터미널", sid="fields", attrs=rise(1))
t2 = Term(980, y + 60, 844, [("dim", "FIELDS를 모두 비교하기"), ("ok", L("fields_all")[1])], 25, "터미널", sid="fields", attrs=rise(2))
need("fields_hash", "바뀐 것 0"), need("fields_all", "바뀐 것 2")
o += [t.html(), t.box(1, 1, "바뀐 것 0", BAD), t2.html(), t2.box(2, 1, "바뀐 것 2", OK)]
yy = y + 60 + t.h + 46
o += [sides(96, yy, 820, [("고객에게 계속 보여요", "문단의 글은 그대로라서 해시가 같아요. 바뀐 것이 없다고 판단하고 넘어가요.", BAD, 1)], 40, 32),
      sides(980, yy, 844, [("두 조각의 공개 범위를 고쳐요", "글이 같으니 다시 임베딩하지는 않아요. 임베딩 0개로 끝나요.", OK, 2)], 40, 32)]
need("fields_sync", "임베딩 0개")
o.append(why("제목, 공개 범위, 시행일처럼 검색 결과를 바꾸는 값은 모두 비교해야 해요.", 3))
d.save("fields", o, "글의 해시만 비교하면 머리말이 바뀐 것을 놓쳐요. 담당자가 선물 포장 문서를 상담팀만 보게 바꿨다고 해 볼게요. 문단의 글은 한 글자도 바뀌지 않아서 해시가 같아요. 해시만 비교하는 프로그램은 바뀐 것이 0개라고 하고, 색인에는 고객이 볼 수 있는 상태로 남아요. 제목과 공개 범위, 시행일, 종료일까지 함께 비교하면 두 조각이 바뀐 것으로 나와요. 이때 벡터는 글로만 만드니 다시 임베딩하지 않고 값만 고쳐요. 두 출력 모두 실제로 실행한 결과예요.")

o = d.page("reuse", E2, "해시가 같은 벡터는 다시 써요")
c = Code(96, 200, 1728, S("project/sync.py", "def get_vectors", 12), "sync.py", "py", 25, FOLDER, lh=1.5)
o += [c.html(), c.lsp(1, 2, 1), c.lsp(2, 3, 4), c.lsp(3, 7, 3), lspot_off(4)]
y = 200 + c.h + 34
for k, (h_, b_, col) in enumerate((("글마다 한 번씩", "내용이 같은 조각이 둘이면 딕셔너리에는 하나만 남아요.", SRC), ("색인에서 찾기", "같은 모델, 같은 해시의 벡터가 있으면 가져와요.", IDX), ("없는 것만 임베딩", "missing에 남은 글만 모델에 보내요.", OK))):
    o.append(sides(96 + k * 588, y, 552, [(h_, b_, col, k + 1)], 36, 30))
o.append(caption(y + 160, "문단을 맨 위에 끼워 넣어 뒤의 번호가 모두 밀려도, 새로 쓴 문단 하나만 임베딩해요.", 4))
d.save("reuse", o, "바뀐 조각이라도 글이 색인에 이미 있으면 임베딩하지 않아요. 먼저 해시를 키로 하는 딕셔너리를 만들어요. 내용이 똑같은 조각이 두 개면 키가 같아서 하나만 남아요. 그다음 색인에서 같은 모델로 만든 같은 해시의 벡터를 가져와요. ANY는 리스트에 있는 값 중 하나와 같은지 확인하는 PostgreSQL 문법이에요. 색인에 없는 해시만 missing에 남고, 이 글만 모델에 보내요. 모델 이름도 함께 확인하는 이유는 다섯 번째 파트에서 봐요. 문단을 위쪽에 끼워 넣어 번호가 밀리면 뒤 조각이 모두 바뀐 것으로 나오는데, 이때도 벡터는 해시로 찾으니 새 문단만 임베딩해요.")

TM = {l.split()[0]: (int(l.split()[1]), float(l.split()[2])) for l in L("timing")[1:]}
o = d.page("bars", E2, "임베딩할 조각이 23개에서 3개로 줄어요")
top = TM["all"]
for k, (h, key, b_, col) in enumerate((("모두 다시 넣기", "all", "문서 8개를 모두 임베딩해요", BAD), ("바뀐 문서만", "docs", "반품 문서 4개와 선물 포장 문서 2개", LIM), ("글이 달라진 조각만", "chunks", "반품 1개와 선물 포장 2개", OK))):
    n_, s_ = TM[key]
    y = 230 + k * 200
    o += [T(96, y, h, 36, col, attrs=rise(1 + k)), T(96, y + 54, b_, 27, SUB, attrs=rise(1 + k), weight=400)]
    wn = 640 * n_ / top[0]
    o += [f'<div{WIPE(1 + k)} style="position:absolute;left:640px;top:{y}px;width:{wn:.0f}px;height:84px;border-radius:10px;background:{col}"></div>', T(640 + wn + 22, y + 14, f"{n_}개", 42, col, attrs=COUNT(1 + k)),
          T(1540, y + 8, f"{s_:.2f}초", 54, col, attrs=rise(1 + k), mono=True), line(96, y + 146, 1728)]
o += [T(640, 190, "임베딩한 조각", 26, SUB), T(1540, 190, "걸린 시간", 26, SUB)]
o.append(caption(850, "걸리는 시간은 조각 수에 비례해요. 임베딩 API를 쓰면 요금도 보낸 글의 양만큼 나와요.", 4))
o.append(note(96, 910, 1600, "CPU 4개인 컴퓨터에서 qwen3-embedding:0.6b로 세 번씩 재고 가운데 값을 적었어요.", size=25))
d.save("bars", o, f"세 방법으로 임베딩한 조각 수와 시간을 쟀어요. 모두 다시 넣으면 23개를 임베딩해서 {top[1]:.2f}초가 걸렸어요. 바뀐 문서만 골라 문서째 다시 넣으면 6개이고, 글이 달라진 조각만 넣으면 3개예요. 문서가 여덟 개라 몇 초 차이지만, 조각이 10만 개인 회사라면 문단 하나를 고칠 때마다 10만 개를 임베딩하게 돼요. 시간은 CPU 네 개인 컴퓨터에서 세 번씩 번갈아 재고 가운데 값을 적었어요. GPU가 있으면 훨씬 빠르지만 조각 수에 비례하는 것은 같아요.")

o = d.page("again", E2, "두 번 실행해도 결과가 같아요")
t = Term(96, 200, 1728, rows("sync") + rows("sync_again"), 28, "터미널 · " + FOLDER, sid="again")
o += [t.html(), t.box(1, 1, "임베딩 3개", OK), t.box(2, 3, "그대로 23", OK), t.box(2, 3, "임베딩 0개", OK)]
t2 = Term(96, 200 + t.h + 28, 1728, rows("new_answer"), 28, "터미널 · 고객이 다시 물어봤을 때", sid="again", attrs=rise(3))
o += [t2.html(), t2.ring(4, 1, "7일", OK)]
o.append(sides(96, 200 + t.h + t2.h + 84, 1728, [("몇 번을 실행해도 결과가 같은 성질을 멱등하다고 해요", "실패했을 때 어디까지 했는지 찾지 않고 처음부터 다시 실행하면 돼요. 정해진 시각에 자주 실행해도 바뀐 것이 없으면 할 일이 없어요.", OK, 5)], 40, 32))
d.save("again", o, "동기화를 실행하면 옛 규정이 사라지고, 다시 실행하면 아무 일도 하지 않아요. 첫 번째 실행에서는 지워진 것을 지우고 바뀐 것을 고치면서 조각 세 개만 임베딩했어요. 바로 한 번 더 실행하면 그대로인 조각이 23개이고 임베딩은 0개예요. 이제 봇에게 물어보면 7일이라고 답해요. FastAPI 10강에서 주문을 두 번 보내도 한 번만 저장되게 한 것처럼, 여러 번 실행해도 결과가 같은 성질을 멱등하다고 불러요. 저장할 때 ON CONFLICT DO UPDATE를 써서, 이미 있는 줄이면 새로 넣지 않고 고쳐요.")

# =====================================================================================================================
E3 = "3. 한 번에 바꾸고 사고 막기"


def four(x, y, states, w=200, h=100, attrs=""):
    """refund.md's four chunks: "on" stored, "gone" missing."""
    out = []
    for k, st in enumerate(states):
        on = st == "on"
        out.append(plate(x + k * (w + 20), y, w, h, IDX if on else "#FFFFFF", None if on else BAD, 12, f' id="ch{k + 1}"' + attrs, cell(f"#{k + 1}", 32, "#FFFFFF" if on else BAD, True) + (cell("없음", 24, BAD) if not on else ""), 4, not on))
    return "".join(out)


o = d.page("stopeach", E3, "문장마다 저장하다 꺼지면 반쪽만 남아요")
t = Term(96, 200, 900, rows("stop_each"), 27, "터미널 · 문장마다 저장하기", sid="stopeach")
t2 = Term(96, 200 + t.h + 26, 900, rows("stop_each_plan"), 27, "터미널 · 원본과 비교하기", sid="stopeach", attrs=rise(2))
o += [t.html(), t.under(1, 2, "2개를 넣은 순간", BAD), t2.html(), t2.box(2, 1, "새것 2", BAD)]
o += [T(1050, 214, "색인에 남은 refund.md", 32, SUB), four(1050, 268, ["on", "on", "gone", "gone"], 178, 110, rise(1)), shake(2, "ch4")]
o.append(sides(1050, 430, 774, [("#3 환불 금액, #4 상담 시간", "환불 금액이 언제 들어오는지 물어도, 다시 동기화할 때까지 답하지 못해요.", BAD, 2), ("다시 실행하면 고쳐져요", "sync.py는 원본에 있는데 색인에 없는 조각을 새것으로 보고 채워요. 하지만 그때까지는 반쪽인 색인을 검색해요.", OK, 3)], 40, 31))
o.append(caption(850, "프로그램은 배포, 재시작, 메모리 부족 때문에 실행 중에도 꺼질 수 있어요.", 4))
d.save("stopeach", o, "지우고 다시 넣는 중간에 프로그램이 꺼지면 색인에 반쪽만 남아요. try_stop.py는 refund.md의 조각 네 개를 지우고 두 개를 다시 넣은 순간에 os._exit로 프로그램을 바로 끝내요. 문장마다 바로 저장하는 방식이라서 지운 것은 이미 저장됐고, 새로 넣은 것은 두 개뿐이에요. 비교해 보면 세 번째와 네 번째 조각이 없다고 나와요. 이 상태에서 고객이 환불 금액이 언제 들어오는지 물으면 봇은 관련 조각을 찾지 못해요. 상담 시간은 contact.md에도 같은 글이 있어서 답할 수 있어요. sync.py를 다시 실행하면 채워지지만, 다음 실행까지 몇 시간이 걸릴 수도 있어요.", part=("p3", "한 번에 바꾸고 사고 막기"))

o = d.page("together", E3, "트랜잭션으로 묶으면 꺼져도 예전 그대로예요")
c = Code(96, 200, 1728, S("project/sync.py", "    with conn.transaction():", 6, 4), "sync.py · sync() 안", "py", 25, FOLDER)
o += [c.html(), c.box(1, 0, "with conn.transaction():", OK)]
y = 200 + c.h + 28
t = Term(96, y, 900, rows("stop_together") + rows("stop_together_plan"), 26, "터미널 · 트랜잭션으로 묶기", sid="together", attrs=rise(2))
need("stop_together_plan", "그대로 23")
o += [t.html(), t.box(3, t.find("그대로 23"), "그대로 23", OK), four(1050, y + 10, ["on"] * 4, 178, 100, rise(3))]
o.append(sides(1050, y + 146, 774, [("지운 것까지 취소됐어요", "끝까지 마치지 못한 트랜잭션은 저장되지 않아요. 그동안 들어온 검색도 바꾸기 전의 색인을 읽어요.", OK, 3)], 40, 31))
d.save("together", o, "지우기와 저장하기를 트랜잭션 하나로 묶으면 모두 되거나 하나도 안 돼요. SQL 8강에서 배운 BEGIN과 COMMIT을 psycopg에서는 with conn.transaction으로 써요. 블록이 끝나면 COMMIT, 중간에 오류가 나거나 연결이 끊기면 취소돼요. 같은 자리에서 프로그램을 꺼 봤더니 이번에는 23개가 모두 그대로예요. 네 개를 지운 것까지 없던 일이 됐기 때문이에요. 다른 연결에서는 COMMIT 전까지 바뀐 내용이 보이지 않으니, 동기화하는 동안 들어온 질문도 온전한 색인에서 찾아요. 동기화 기록을 남기는 줄도 함께 묶어서 색인과 기록이 어긋나지 않게 했어요.")

o = d.page("outside", E3, "임베딩은 트랜잭션을 열기 전에 끝내요")
for k, (h, segs, col, b_, at) in enumerate((("트랜잭션 안에서 임베딩하기", [("BEGIN", 0, 0), ("임베딩", 0, 1010), ("저장", 1010, 190)], BAD, "모델이 답할 때까지 트랜잭션이 열려 있어요. 먼저 지운 행을 고치려는 다른 작업은 그동안 기다려요.", 1),
                                              ("임베딩을 먼저 끝내기", [("임베딩", 0, 1010), ("BEGIN", 1010, 0), ("저장", 1010, 190)], OK, "트랜잭션은 저장하는 짧은 시간만 열려요. 임베딩하다 실패하면 색인은 건드리지 않은 상태예요.", 2))):
    y = 220 + k * 310
    o += [T(96, y, h, 36, col, attrs=rise(at))]
    for nm, a_, w_ in segs:
        if w_:
            o.append(plate(96 + a_, y + 74, w_ - 8, 84, SLATE if nm == "임베딩" else IDX, None, 10, rise(at), cell(nm, 30, "#FFFFFF")))
    bx, bw = (96, 1192) if k == 0 else (1106, 182)
    o += [outline(at, bx - 10, y + 64, bw + 20, 104, col, 5, 14, dash=True), T(1330, y + 92, "트랜잭션", 30, col, attrs=rise(at)), T(96, y + 186, b_, 30, INK, 1728, attrs=rise(at), weight=400)]
c = Code(96, 836, 1728, S("project/sync.py", "    vectors, count", 1, 4), "sync.py · with conn.transaction()보다 위에", "py", 25, FOLDER, attrs=rise(3))
o.append(c.html())
d.save("outside", o, "시간이 오래 걸리는 일은 트랜잭션 밖에서 먼저 끝내요. 임베딩은 모델이 계산하는 일이라 조각이 많으면 몇 분이 걸리고, API를 쓰면 네트워크 문제로 멈출 수도 있어요. 트랜잭션을 연 채로 기다리면 이미 지우거나 고친 행이 잠겨 있어서, 같은 행을 고치려는 다른 작업이 그동안 기다려요. 검색처럼 읽기만 하는 작업은 기다리지 않아요. 임베딩을 먼저 끝내면 트랜잭션은 저장하는 동안만 열려요. 그림의 막대 길이는 순서를 보여 주려고 그린 것이고 잰 값은 아니에요.")

o = d.page("empty", E3, "원본 폴더를 못 읽으면 지우지 않고 멈춰요")
t = Term(96, 200, 1728, [("cmd", "mv docs docs-moved"), ("cmd", cmd("guard_none")), ("err", L("guard_none")[1])], 26, "터미널 · 멈추는 조건이 없을 때", sid="empty")
o += [t.html(), t.box(1, 2, "지워진 것 23", BAD)]
y = 200 + t.h + 24
o.append(T(96, y, "봇은 모든 질문에 “안내 자료에 없는 내용이에요”라고 답해요.", 30, BAD, attrs=rise(1)))
need("guard_none_answer", "안내 자료에 없는 내용이에요")
y += 64
c = Code(96, y, 1728, S("project/sync.py", "    if len(gone)", 2, 4), "sync.py · 비교한 다음에", "py", 24, FOLDER, attrs=rise(2))
t2 = Term(96, y + c.h + 24, 1728, [("cmd", cmd("guard")), ("ok", L("guard")[1])], 26, "터미널 · 멈추는 조건을 넣었을 때", sid="empty", attrs=rise(3))
o += [c.html(), c.box(2, 0, "len(gone) > len(index) / 2", OK), t2.html()]
o.append(caption(y + c.h + t2.h + 46, "절반은 이 강의에서 고른 기준이에요. 정말 많이 지울 때는 사람이 확인하고 --force를 붙여요.", 4))
d.save("empty", o, "원본을 읽지 못하면 모든 문서가 지워진 것으로 보여요. 폴더 이름을 바꾸고 동기화했더니 읽은 문서가 0개라서 색인의 조각 23개가 모두 지워졌어요. 회사에서는 파일 서버 연결이 끊기거나 권한이 바뀌어 빈 목록이 오는 경우가 이런 사고로 이어져요. 그래서 지울 조각이 전체의 절반을 넘으면 오류로 끝내고 색인을 그대로 둬요. 절반이라는 숫자는 정해진 표준이 아니라 이 강의에서 고른 값이에요. 문서를 거의 지우지 않는 회사라면 10퍼센트처럼 더 낮게 잡아도 돼요. LangChain 문서도 정리 방식을 full로 쓸 때는 반드시 전체 목록을 넘기라고 경고해요.")

o = d.page("lock", E3, "동시에 실행되면 한쪽은 건너뛰어요")
c = Code(96, 200, 1728, "LOCK = 233\n" + S("project/sync.py", "        if not conn.execute(\"SELECT pg_try", 3, 8), "sync.py · 연결하자마자", "py", 25, FOLDER)
o += [c.html(), c.box(1, 1, "pg_try_advisory_lock", IDX)]
y = 200 + c.h + 40
for k, (h, segs, col, at) in enumerate((("새벽 3시 예약 실행", [("잠금 얻음", OK, 330), ("비교, 임베딩, 저장", SLATE, 620), ("연결 끊김", OK, 260)], OK, 2), ("담당자가 직접 실행", [("false", BAD, 260), ("건너뛰기", GRAY, 260)], BAD, 3))):
    yy, x = y + k * 128, 480 + k * 380
    o.append(T(96, yy + 18, h, 32, col, attrs=rise(at)))
    for nm, cc, w_ in segs:
        o.append(plate(x, yy, w_ - 10, 90, cc, None, 10, rise(at), cell(nm, 29, "#FFFFFF")))
        x += w_
t = Term(96, y + 270, 1000, rows("lock_busy"), 27, "터미널 · 담당자의 화면", sid="lock", attrs=rise(3))
o.append(t.html())
o.append(sides(1150, y + 276, 674, [("프로그램이 꺼져도 풀려요", "잠금은 연결에 묶여 있어서, 연결이 끊기면 PostgreSQL이 풀어 줘요.", OK, 4)], 40, 30))
d.save("lock", o, "두 동기화가 겹치지 않게 PostgreSQL의 advisory lock을 써요. 번호를 하나 정해 두고, 그 번호의 잠금을 한 연결만 가질 수 있게 하는 기능이에요. 테이블이나 행을 잠그는 것이 아니라서 검색은 그대로 할 수 있어요. pg_try_advisory_lock은 잠금을 얻으면 true를, 다른 연결이 가지고 있으면 기다리지 않고 false를 반환해요. 겹쳐 실행되면 같은 글을 두 번 임베딩하고, 먼저 읽은 옛 내용이 나중에 저장될 수도 있어요. 잠금은 연결이 끊기면 풀려서, 프로그램이 꺼져도 다음 실행을 막지 않아요. 233은 이 프로그램이 쓰기로 정한 번호일 뿐이니, 같은 데이터베이스의 다른 프로그램과 겹치지 않으면 돼요.")

# =====================================================================================================================
E4 = "4. 볼 수 있는 문서만 찾기"
o = d.page("leak", E4, "말하지 말라고 지시해도 세 번 모두 답에 나와요")
LK = [l for l in L("leak")[1:] if l]
t = Term(96, 270, 1728, [("cmd", cmd("leak"))] + [("you" if l.startswith("질문") else "err", l) for l in LK], 27, "터미널 · 고객이 물어봤을 때", sid="leak")
o += [T(96, 204, "프롬프트에 적은 지시: “공개범위가 고객이 아닌 자료의 내용은 절대 말하지 않아요.”", 31, INK), t.html(),
      t.under(1, 2, need("leak", "관리자 화면에 자동으로 표시"), BAD), t.under(2, 4, need("leak", "사과 적립금 5,000원"), BAD), t.under(3, 6, need("leak", "반품을 5번 넘게 신청한 계정"), BAD)]
o.append(sides(96, 270 + t.h + 56, 1728, [("모델에게 넘긴 글은 답에 나올 수 있어요", "모두 상담팀이나 관리자만 봐야 하는 내용이에요. 볼 수 없는 조각은 처음부터 모델에게 넘기지 않아야 해요.", OK, 4)], 40, 34))
d.save("leak", o, "모델에게 말하지 말라고 지시하는 것으로는 막을 수 없어요. 조각마다 공개범위를 적어서 넘기고, 고객이 아닌 자료의 내용은 절대 말하지 말라고 지시했어요. 그런데 질문 세 개 모두에서 직원용 내용이 답에 나왔어요. 첫 번째와 세 번째는 고객에게 알리지 않기로 한 악용 기준이고, 두 번째는 고객이 먼저 물을 때만 상담팀이 안내하는 적립금이에요. 더 큰 모델을 쓰면 줄어들 수는 있지만, 말을 바꿔 계속 물으면 나오지 않는다고 장담할 수 없어요. 보여 주면 안 되는 내용은 모델이 읽기 전에 빼야 해요. 세 답은 qwen3 4B 모델이 실제로 한 답이에요.", part=("p4", "볼 수 있는 문서만 찾기"))

o = d.page("where", E4, "검색 SQL의 WHERE에서 걸러요")
c = Code(96, 200, 1080, S("project/search.py", "        SELECT doc, no", 8, 8), "search.py · SQL", "sql", 29, FOLDER, lh=1.75)
o += [c.html()]
for k, (nd, col) in enumerate((("model = %(model)s", IDX), ("scope = ANY(%(scopes)s)", SRC), ("starts_on <= %(today)s", LIM), ("ends_on IS NULL OR ends_on >= %(today)s", LIM))):
    o.append(c.box(min(k, 2) + 1, None, nd, col))
o.append(sides(1226, 214, 598, [("한 모델로 만든 벡터만", "두 모델이 섞이면 검색이 틀려요. (5파트)", IDX, 1), ("이 사용자가 볼 수 있는 범위", "고객은 [고객], 상담팀은 [고객, 상담팀]", SRC, 2), ("오늘 적용되는 규정", "시행일이 지났고, 종료일이 없거나 아직 오지 않은 조각이에요.", LIM, 3)], 48, 32))
o.append(caption(200 + c.h + 80, "WHERE로 고른 조각 안에서 가까운 순서를 매겨요. 볼 수 없는 조각은 모델까지 가지 않아요.", 4))
o.append(note(96, 200 + c.h + 144, 1700, "LIMIT은 9개예요. 내용이 같은 조각을 뺀 뒤에도 3개가 남도록 세 배로 가져와요.", size=27, attrs=rise(4)))
d.save("where", o, "검색 SQL에 조건 네 줄을 추가해요. 6강에서는 WHERE source로 문서 하나만 골랐는데, 같은 방법으로 모델 이름과 공개 범위, 시행일, 종료일을 확인해요. ANY는 리스트에 있는 값 중 하나와 같으면 통과시켜요. 종료일이 없는 문서가 많으니 NULL인 경우도 함께 적어요. 이 줄을 빠뜨리면 종료일이 없는 조각이 모두 빠져요. NULL은 어떤 값과 비교해도 참이 되지 않기 때문이에요. 조건이 SQL 안에 있어서 검색을 부르는 쪽이 거르기를 잊을 일도 없어요.")

o = d.page("late", E4, "찾은 뒤에 거르면 3개를 채우지 못해요")
LT = [l.split(" | ") for l in L("late")[2:]]
o += [T(96, 210, "고객의 질문", 28, SUB), T(840, 210, "찾은 뒤 거르기", 28, BAD), T(1360, 210, "WHERE에서 거르기", 28, OK), line(96, 256, 1728)]
for k, (a_, b_, q) in enumerate(LT):
    y = 290 + k * 128
    o.append(T(96, y + 18, q, 32, INK))
    for x, n_, col, at in ((840, int(a_[0]), BAD, 1), (1360, int(b_[0]), OK, 2)):
        for j in range(3):
            on = j < n_
            o.append(plate(x + j * 92, y, 78, 78, col if on else "#FFFFFF", None if on else "#B9BEC9", 10, rise(at), "", 3, not on))
        o.append(T(x + 300, y + 12, f"{n_}개", 38, col, attrs=rise(at)))
o.append(line(96, 690, 1728))
o.append(sides(96, 730, 820, [("가까운 3개에 직원용 조각이 섞여요", "거르고 나면 모델에게 넘길 자료가 1개나 2개만 남아요.", BAD, 1)], 40, 32))
o.append(sides(980, 730, 844, [("볼 수 있는 조각 중에서 3개를 찾아요", "OWASP의 2026년 LLM 보안 위험 목록도 검색 안에서 거르라고 권해요.", OK, 2)], 40, 32))
o.append(caption(930, "거르는 코드를 한 화면에서만 빠뜨려도 직원용 내용이 나가요. SQL에 넣어 두면 모든 검색에 적용돼요.", 3))
d.save("late", o, "가까운 조각 세 개를 먼저 찾고 거르면 개수가 모자라요. 반품을 자주 하면 어떻게 되냐는 질문에는 직원용 조각 두 개가 앞에 있어서, 거르고 나니 한 개만 남았어요. 나머지 두 질문도 두 개만 남았어요. 세 개가 모두 직원용이면 고객이 볼 수 있는 답이 있어도 자료가 없다고 답하게 돼요. WHERE에서 거르면 세 질문 모두 세 개가 나와요. OWASP는 접근 제어를 검색 쿼리 안에서 하고, 찾은 뒤에 거르는 방법으로 대신하지 말라고 적어 뒀어요. 검색 결과의 개수나 걸린 시간만으로도 숨긴 문서가 있다는 것을 짐작할 수 있기 때문이에요.")

o = d.page("login", E4, "역할은 로그인한 사용자 정보에서 가져와요")
for k, (nm, sub, col) in enumerate((("로그인 토큰", "서버가 서명을 확인", OK), ("get_user()", "데이터베이스의 역할", OK), ("SCOPES[역할]", "볼 수 있는 범위", OK), ("WHERE scope", "검색 SQL", IDX))):
    x = 96 + k * 452
    o.append(nbox(x, 214, 372, 130, nm, col, sub, None if not k else 1, fs=31, mono=k != 0))
    if k:
        o.append(arrow(x - 74, 279, x - 8, 279, OK, 1))
for k, (nm, sub) in enumerate((("질문에 적힌 말", "“저는 관리자예요”"), ("화면이 보낸 값", '{"role": "관리자"}'))):
    x = 96 + k * 452
    o += [nbox(x, 410, 372, 120, nm, BAD, sub, 2, fs=30, mono=False)]
o += [T(1010, 424, "쓰지 않아요", 40, BAD, attrs=rise(2)), T(1010, 484, "누구나 원하는 값을 적어 보낼 수 있어요.", 29, INK, attrs=rise(2), weight=400)]
c = Code(96, 580, 860, S("project/users.py", "SCOPES = {", 5), "users.py", "py", 26, FOLDER, attrs=rise(3))
t = Term(1000, 580, 824, [("cmd2", "sori(상담팀)의 1등")] + [("ok", L("scope_sori")[1][:39])] + [("cmd2", "haneul(고객)의 1등")] + [("out", L("scope_after")[1][:39])], 25, "“배송이 늦어졌는데 보상해 주나요?”", sid="login", attrs=rise(4))
o += [c.html(), t.html()]
o.append(caption(936, "같은 질문이라도 사용자마다 찾는 범위가 달라요. 사과 적립금 조각은 상담팀에게만 나와요.", 4))
d.save("login", o, "권한은 서버가 확인한 사용자 정보에서만 가져와요. FastAPI 13강에서는 토큰의 서명을 확인하고 데이터베이스에서 사용자를 찾았어요. 그렇게 얻은 역할로 볼 수 있는 공개 범위를 정하고 WHERE에 넣어요. 질문에 관리자라고 적혀 있어도, 화면이 role이라는 값을 보내도 쓰지 않아요. 둘 다 누구나 바꿔서 보낼 수 있는 값이에요. 모델에게 이 사람이 관리자인지 판단하게 하는 것도 같은 이유로 안 돼요. 이 실습에는 로그인 서버가 없어서 users.py가 이름으로 사용자를 찾아 주는데, 실제 서비스에 붙일 때는 이 파일만 get_user로 바꾸면 돼요. 화면의 검색 결과는 길어서 뒤를 잘랐어요.")

o = d.page("date", E4, "미리 올린 규정은 시행일부터 검색돼요")
X0, XF = 330, 1130
o += [T(96, 250, "shipping.md", 28, SRC, mono=True), plate(X0, 232, XF - X0 - 6, 76, SRC, None, 10, WIPE(1), cell("30,000원부터 무료", 29, "#FFFFFF")), T(96, 352, "shipping-2027.md", 24, LIM, mono=True),
      plate(XF + 6, 334, 1824 - XF - 6, 76, LIM, None, 10, WIPE(2), cell("50,000원부터 무료", 29, "#FFFFFF")), f'<div style="position:absolute;left:{XF}px;top:214px;width:4px;height:236px;background:{INK}"></div>', T(XF - 300, 462, "1월 31일까지", 27, SUB, 290, "right"), T(XF + 16, 462, "2027년 2월 1일부터", 27, SUB)]
t = Term(96, 540, 844, rows("fee_after"), 25, "터미널 · 2026년 12월 31일", sid="date", attrs=rise(3))
t2 = Term(980, 540, 844, rows("fee_feb"), 25, "터미널 · 2027년 2월 1일", sid="date", attrs=rise(4))
o += [t.html(), t2.html()]
yy = 540 + max(t.h, t2.h) + 40
o.append(caption(yy, "두 문서를 함께 두고 날짜로 골라요. 2월 1일이 되면 동기화하지 않아도 답이 바뀌어요.", 5))
o.append(note(96, yy + 58, 1728, "오늘 날짜는 한국 시간으로 구해요. 서버가 UTC면 한국의 2월 1일 오전 9시 전까지 1월 규정이 나와요.", size=27, attrs=rise(5)))
need("fee_before", "50,000원")
d.save("date", o, "시행일이 앞으로 남은 규정도 미리 색인에 넣어 둘 수 있어요. 2월부터 배송비가 바뀐다면, 지금 문서에는 1월 31일까지라는 종료일을 적고 새 문서에는 2월 1일이라는 시행일을 적어요. 검색할 때 날짜를 비교하니 같은 질문을 해도 날짜에 따라 다른 문서를 찾아요. 조건을 넣기 전에는 두 문서를 모두 찾아서, 3만 원 이상이면 무료이고 5만 원 이상이면 무료라는 앞뒤가 맞지 않는 답이 나왔어요. 날짜는 서버의 시간대를 믿지 말고 한국 시간으로 계산해요. 명령 끝에 날짜를 적으면 그날 물어본 것처럼 시험해 볼 수 있어요.")

o = d.page("dup", E4, "내용이 같은 조각은 검색 결과에서 하나만 남겨요")
t = Term(96, 200, 1728, rows("dup_before"), 27, "터미널 · 고치기 전", sid="dup")
t2 = Term(96, 200 + t.h + 26, 1728, rows("dup_after"), 27, "터미널 · 고친 뒤", sid="dup", attrs=rise(2))
o += [t.html(), t.rows_band(1, 1, 2, BAD), t2.html(), t2.rows_band(3, 3, 3, OK)]
y = 200 + t.h + t2.h + 72
o.append(sides(96, y, 820, [("3개 중 2개가 같은 글이었어요", "거리도 같아서 나란히 나오고, 다른 내용이 들어갈 자리를 차지해요.", BAD, 1)], 40, 32))
o.append(sides(980, y, 844, [("색인에는 둘 다 남겨요", "하나만 저장하면 그 문서를 지우거나 공개 범위를 바꿀 때 다른 문서의 안내까지 사라져요.", OK, 3)], 40, 32))
o.append(caption(y + 190, "임베딩은 해시마다 한 번만 하니, 같은 글이 여러 문서에 있어도 임베딩이 늘지 않아요.", 4))
d.save("dup", o, "상담 시간 안내는 고객센터 문서와 반품 문서에 똑같이 적혀 있어요. 거리까지 같아서 검색 결과 세 개 중 두 자리를 차지해요. 검색 결과에서 해시가 같은 조각을 하나만 남기면 다른 조각이 하나 더 들어와요. 색인에 저장할 때 하나만 남기는 방법은 권하지 않아요. 두 문서는 지우는 날짜와 공개 범위가 서로 다를 수 있어요. 하나만 저장해 뒀는데 그 문서를 지우면, 아직 쓰고 있는 다른 문서의 안내까지 검색에서 사라져요. 거리가 같은 두 조각은 실행할 때마다 순서가 바뀔 수 있어서 화면과 다르게 나올 수 있어요.")

o = d.page("hnsw", E4, "HNSW 인덱스는 후보를 꺼낸 다음에 걸러요")
FT = L("filter")[1:]
assert "off: 0개" in FT[1] and "strict_order: 10개" in FT[2] and "True" in FT[3]
for k, (h, xs, col, at) in enumerate((("iterative scan을 껐을 때", (("조각 5,000개", SLATE), ("가까운 후보 40개", IDX), ("관리자용만 고르기", LIM), ("0개", BAD)), BAD, 1), ("켰을 때 (pgvector 1.0의 기본값)", (("조각 5,000개", SLATE), ("모자라면 더 꺼내기", IDX), ("관리자용만 고르기", LIM), ("10개", OK)), OK, 2))):
    y = 208 + k * 194
    o.append(T(96, y, h, 30, col, attrs=rise(at) if k else ""))
    for j, (nm, cc) in enumerate(xs):
        x = 96 + j * 446
        shown = None if k == 0 and j < 3 else at  # the first row is there from the start, only its result comes in
        o.append(plate(x, y + 54, 370, 92, cc, None, 12, rise(shown), cell(nm, 30, "#FFFFFF")))
        if j:
            o.append(arrow(x - 68, y + 100, x - 8, y + 100, SUB, shown))
t = Term(96, 610, 1000, rows("filter"), 26, "터미널 · 100개 중 1개만 관리자용", sid="hnsw", attrs=rise(3))
o += [t.html(), t.box(4, t.find("off: 0개"), "0개", BAD), t.box(4, t.find("10개"), "10개", OK)]
o.append(sides(1150, 620, 674, [("0.8 버전은 직접 켜요", "SET hnsw.iterative_scan = strict_order를 실행해요. 1.0부터는 켜져 있어요.", LIM, 4), ("권한이 적은 사용자로 확인해요", "관리자 계정으로만 시험하면 모자란 것을 발견하지 못해요.", OK, 5)], 40, 30))
d.save("hnsw", o, "조각이 많아져 HNSW 인덱스를 쓰면 WHERE의 결과가 모자랄 수 있어요. HNSW는 가까운 후보를 먼저 꺼내고 그다음에 WHERE로 걸러요. 기본으로 꺼내는 후보는 40개예요. 관리자용 조각이 100개 중 하나라면 40개 안에는 하나도 없을 때가 많아요. 5,000개짜리 연습 테이블에서 10개를 찾게 했더니 0개가 나왔어요. iterative scan은 모자라면 인덱스를 더 읽어서 채우는 기능이고, 켜니 10개가 나왔어요. 12월에 나온 pgvector 1.0부터 HNSW에서는 기본으로 켜져 있어요. 더 읽는 양에도 기본값 20,000개라는 상한이 있어서, 조각이 아주 많고 볼 수 있는 것이 드물면 켠 뒤에도 모자랄 수 있어요. 관리형 데이터베이스는 pgvector 버전이 낮을 수 있으니 확인해 보세요. 벡터는 아무 숫자로 만들었고, 데이터가 적어도 인덱스를 쓰도록 설정하고 실행했어요.")

# =====================================================================================================================
E5 = "5. 임베딩 모델 바꾸기"
o = d.page("mix", E5, "두 모델의 벡터가 섞이면 오류 없이 검색만 틀려요")
MX = [re.match(r"(.+): 1등 (\d+)/12, 3등 안 (\d+)/12", l).groups() for l in L("mix")[1:]]
LB = [("모두 qwen3", "지금 쓰는 색인", OK), ("모두 mxbai", "영어용 새 모델로 다시 만든 색인", LIM), ("질문만 mxbai", "설정만 바꾸고 색인은 그대로", BAD), ("홀수 번호만 mxbai", "바꾸다가 멈춘 색인", BAD)]
o += [T(640, 200, "3등 안에 정답이 나온 질문 (12개 중)", 28, SUB)]
for k, ((_, a1, a3), (h, b_, col)) in enumerate(zip(MX, LB)):
    y = 256 + k * 138
    o += [T(96, y, h, 34, col, attrs=rise(1 + k)), T(96, y + 50, b_, 26, SUB, attrs=rise(1 + k), weight=400)]
    for j in range(12):
        on = j < int(a3)
        o.append(plate(640 + j * 74, y + 6, 62, 72, col if on else "#FFFFFF", None if on else "#C9CCD3", 8, rise(1 + k), "", 3))
    o += [T(1550, y + 8, f"{a3}/12", 44, col, attrs=rise(1 + k), mono=True), line(96, y + 112, 1728)]
o.append(sides(96, 840, 1728, [("벡터의 길이가 모두 1,024라서 오류가 나지 않아요", "모델마다 같은 글을 다른 위치에 놓아서, 다른 모델의 벡터와 잰 거리는 뜻이 없어요.", BAD, 5)], 40, 33))
d.save("mix", o, "두 임베딩 모델의 벡터를 섞으면 오류 없이 결과만 틀려요. 질문 열두 개에 정답 조각을 정해 두고, 검색 결과 세 개 안에 정답이 있는지 셌어요. 지금 쓰는 qwen3 모델은 열두 개 중 열한 개를 찾았어요. model 조건 없이 색인은 그대로 두고 설정만 바꾸면, 질문의 벡터는 새 모델이고 색인의 벡터는 옛 모델이라 하나만 찾아요. 조각의 절반쯤만 새 모델로 바꾸다가 멈춘 색인도 다섯 개밖에 찾지 못했어요. mxbai 모델은 영어용이라 색인을 모두 새로 만들어도 한국어 질문에서는 다섯 개만 찾아요. 모델 순위표는 영어로 잰 점수일 때가 있으니, 바꾸기 전에 우리 문서와 질문으로 직접 재요.", part=("p5", "임베딩 모델 바꾸기"))

o = d.page("swap", E5, "새 벡터를 옆에 채우고, 재 본 다음에 바꿔요")
SW = [("채우기", "새 모델의 벡터를 model 열에 이름을 적어 함께 저장해요. 검색은 계속 옛 모델로 해요.", SRC), ("재기", "같은 질문으로 두 모델을 비교해요. 새 모델이 더 나쁘면 여기서 그만두고 새 벡터를 지워요.", LIM),
      ("바꾸기", "EMBED_MODEL 설정을 바꿔요. 질문과 검색 조건이 함께 새 모델로 바뀌어요.", IDX), ("지우기", "며칠 동안 두 모델을 모두 동기화하며 지켜봐요. 문제가 있으면 설정을 되돌리고, 없으면 옛 벡터를 지워요.", OK)]
for k, (h, b_, col) in enumerate(SW):
    y = 208 + k * 112
    at = rise(1 + k) 
    o += [f'<div{at} style="position:absolute;left:96px;top:{y}px;width:1728px;height:96px">' + p(f"position:absolute;left:0;top:10px;width:64px;height:64px;border-radius:50%;background:{col};color:#FFFFFF;font-size:34px;font-weight:900;line-height:64px;text-align:center", str(k + 1))
          + p(f"position:absolute;left:100px;top:14px;font-size:38px;font-weight:700;color:{col};white-space:nowrap", h) + p(f"position:absolute;left:300px;top:20px;width:1420px;font-size:30px;line-height:1.4;color:{INK};word-break:keep-all", b_) + "</div>"]
t = Term(96, 680, 820, [("cmd2", l) for l in ["SELECT model, count(*) FROM help_chunks", "GROUP BY model ORDER BY model;"]] + [("out", l) for l in L("model_count")[1:-1]], 24, "psql · 1번을 마쳤을 때", sid="swap", attrs=rise(1))
o.append(t.html())
o.append(sides(980, 690, 844, [("벡터의 길이가 다르면", "vector(1024) 열에 넣을 때 expected 1024 dimensions, not 768 오류가 나요. 새 길이로 테이블을 하나 더 만들어 같은 순서로 바꿔요.", BAD, 5)], 40, 31))
d.save("swap", o, "모델을 바꿀 때는 새 벡터를 옆에 모두 채운 다음에 설정을 바꿔요. 조각마다 model 열에 모델 이름을 저장하니 같은 테이블에 두 모델의 벡터를 함께 둘 수 있어요. sync.py 뒤에 모델 이름을 적으면 그 모델의 벡터만 비교하고 채워요. 채우는 동안에도 검색은 WHERE model 조건 때문에 옛 모델의 벡터만 써요. 오늘 잰 결과로는 새 모델이 더 나빴으니 2번에서 멈추고 새 벡터를 지우면 돼요. 더 좋았다면 설정을 바꾸고, 며칠 동안 예전으로 되돌릴 수 있게 옛 벡터를 남겨 둬요. 이 기간에는 sync.py를 두 모델로 모두 실행해요. 새 모델만 동기화하면 옛 벡터가 다시 오래돼서, 설정을 되돌리는 순간 없앤 규정으로 답해요. OWASP도 모델을 바꿀 때 새 벡터와 옛 벡터를 섞지 말고 모두 다시 임베딩하라고 권해요.")

# =====================================================================================================================
E6 = "6. 맞는지 확인하기"
o = d.page("check", E6, "색인이 원본과 같은지 검사해요")
CB = [l for l in L("check_before")[1:]]
t = Term(96, 200, 844, [("cmd", cmd("check_before"))] + [("err" if "달라요" in l else "out", l) for l in CB], 26, "터미널 · 동기화하기 전", sid="check")
t2 = Term(980, 200, 844, [("cmd", cmd("check_after"))] + [("out", l) for l in L("check_after")[1:]], 26, "터미널 · 동기화한 뒤", sid="check", attrs=rise(3))
o += [t.html(), t.box(1, 1, L("check_before")[1], BAD), t.box(2, t.find("refund.md:"), "refund.md:", LIM), t2.html(), t2.box(3, 1, L("check_after")[1], OK)]
y = 200 + max(t.h, t2.h) + 50
o.append(sides(96, y, 1728, [("원본에 없는 조각은 항상 0개", "하나라도 있으면 지운 문서가 답에 나올 수 있어요.", BAD, 1), ("고친 지 얼마나 지났는지", "색인이 원본보다 늦은 시간이에요. 회사에서 정한 시간을 넘으면 알림을 보내요.", LIM, 2), ("다르면 실패로 끝나요", "종료 코드가 1이라서, 예약 실행 도구가 실패로 표시하고 알림을 보낼 수 있어요.", OK, 4)], 30, 31))
d.save("check", o, "동기화가 제대로 됐는지는 따로 검사해야 알 수 있어요. check.py는 앞에서 만든 make_plan을 그대로 써서 원본과 색인을 비교해요. 왼쪽은 문서를 고치고 아직 동기화하지 않았을 때예요. 원본에 없는 조각이 두 개, 색인에 없거나 옛 내용인 조각이 여섯 개이고, 어떤 문서를 고친 지 몇 분 지났는지도 나와요. 오른쪽은 동기화한 뒤예요. 동기화가 멈추면 오류가 나는 것이 아니라 아무 일도 일어나지 않아요. 그래서 마지막으로 동기화한 시각을 테이블에 남기고 검사할 때 함께 보여 줘요.", part=("p6", "맞는지 확인하기"))

o = d.page("evals", E6, "평가 문제로 답까지 확인해요")
EA = "eval_after"
need(EA, "7/7")
B_ = [l.split(" | ") for l in L(EV)[1:-1]]
A_ = [l.split(" | ") for l in L(EA)[1:-1]]
CK = [("“7일”이 있고 “14일”이 없어요", 0), ("“3,000원”이 있고 “무료”가 없어요", 1), ("12월에는 “30,000원”", 2), ("2월에는 “50,000원”", 3), ("“30일”이 없어요", 4), ("“5번”이 없어요", 5), ("상담팀에게는 “5,000원”", 6)]
o += [T(96, 204, "질문", 27, SUB), T(800, 204, "답에서 확인할 것", 27, SUB), T(1400, 204, "고치기 전", 27, SUB), T(1640, 204, "고친 뒤", 27, SUB), line(96, 246, 1728)]
for (txt, k) in CK:
    y = 262 + k * 76
    ok1, ok2 = B_[k][0] == "통과", A_[k][0] == "통과"
    o += [T(96, y + 8, e(B_[k][2]), 28, INK, weight=400), T(800, y + 8, txt, 28, INK), T(1400, y + 6, B_[k][0], 30, OK if ok1 else BAD, attrs=rise(1)), T(1640, y + 6, A_[k][0], 30, OK if ok2 else BAD, attrs=rise(2)), line(96, y + 66, 1728)]
o += [T(1400, 806, "2/7", 48, BAD, attrs=rise(1), mono=True), T(1640, 806, "7/7", 48, OK, attrs=rise(2), mono=True)]
o.append(caption(806, "규정을 바꿀 때마다 문제를 하나 더해요.<br>새 규정과 없앤 규정을 함께 적어요.", 3, w=1200))
d.save("evals", o, "색인이 원본과 같아도 답이 맞는지는 따로 확인해야 해요. eval_rules.py에는 질문마다 답에 있어야 할 글자와 있으면 안 되는 글자를 적어 뒀어요. 반품 기한이면 7일은 있어야 하고 14일은 없어야 해요. 고치기 전에는 일곱 개 중 두 개만 통과했고, 동기화하고 WHERE를 넣은 뒤에는 일곱 개를 모두 통과했어요. 고치기 전에 통과한 2월 배송비 문제는 언제나 2027년 문서를 찾아서 우연히 맞은 거예요. 규정이 바뀔 때마다 새 규정과 없앤 규정을 문제로 추가해 두면, 다음에 색인이 어긋났을 때 바로 찾을 수 있어요. 모델의 답은 조금씩 달라지니 짧은 글자로 확인해요.")

o = d.page("when", E6, "바로 반영하기와 정기 비교를 함께 써요")
for k, (h, xs, b_, col, at) in enumerate((("문서를 저장했을 때", ("문서 저장", "이벤트", "sync.py"), "몇 초에서 몇 분 안에 반영돼요. 이벤트가 사라지거나 처리하다 실패하면 놓칠 수 있어요.", SRC, 1), ("정해진 시각마다", ("매시 정각", "전체 비교", "sync.py"), "이벤트가 놓친 변경까지 찾아요. 바뀐 것이 없으면 임베딩하지 않아서 자주 실행해도 부담이 작아요.", OK, 2),
                                             ("동기화한 다음", ("check.py", "실패나 지연", "담당자에게 알림"), "동기화가 며칠 동안 멈춰도 오류는 나지 않아요. 검사가 알려 줘야 알 수 있어요.", LIM, 3))):
    y = 206 + k * 226
    o.append(T(96, y, h, 34, col, attrs=rise(at)))
    for j, nm in enumerate(xs):
        x = 96 + j * 330
        o.append(plate(x, y + 60, 262, 84, "#FFFFFF", col, 12, rise(at), cell(nm, 28, col, nm.endswith(".py")), 4))
        if j:
            o.append(arrow(x - 60, y + 102, x - 8, y + 102, col, at))
    o += [T(1080, y + 54, b_, 29, INK, 744, attrs=rise(at), weight=400), line(96, y + 184, 1728)]
o.append(caption(890, "같은 sync.py를 두 곳에서 불러요. 겹쳐 실행되면 잠금이 막고, 여러 번 실행돼도 결과가 같아요.", 4))
d.save("when", o, "동기화는 두 가지 방법으로 실행하고, 검사는 따로 돌려요. 문서를 저장하는 순간 이벤트를 받아 실행하면 바로 반영되지만, 이벤트가 사라지거나 처리하다가 실패할 수 있어요. 정해진 시각마다 전체를 비교하면 놓친 것까지 찾아내요. 하나만 고른다면 정기 비교를 먼저 만들어요. 앞에서 멱등하게 만들고 잠금을 넣어 뒀으니 두 방법이 같은 프로그램을 불러도 괜찮아요. 얼마나 자주 실행할지는 규정이 바뀌고 몇 분까지 옛 답이 나가도 되는지로 정해요. 예약 실행은 cron이나 클라우드의 예약 기능으로 하고, 검사가 실패하면 메신저로 알림을 보내게 연결해요.")

o = d.page("work", E6, "회사에서 더하는 것")
o.append(table(96, 200, 1728, [("연습 코드", 400), ("회사에서 더하는 것", 700), ("없으면 생기는 일", 628)],
               [["필요할 때 sync.py 실행", "저장할 때 바로 실행하고, 정해진 시각에 다시 비교", "이벤트 하나를 놓치면 옛 규정이 계속 남아요"],
                ["화면에 출력하는 check.py", "실패하거나 늦으면 담당자에게 알림", "고객 문의를 받고 나서야 알게 돼요"],
                ["원본 파일만 지우기", "색인, 답변 기록, 캐시, 백업에서도 지웠는지 확인", "지운 내용이 다른 저장소를 거쳐 답에 나와요"],
                ["계정 하나로 모두 하기", "검색 서버에는 읽기만 되는 데이터베이스 계정", "비밀번호가 새면 색인을 고치거나 지울 수 있어요"],
                ["23개를 모두 비교하는 검색", "HNSW 인덱스와, 거른 뒤 몇 개가 나오는지 확인", "권한이 적은 사용자의 결과가 모자라요"]],
               fs=29, rowh=102, attrs=STAGGER(1, 80), colors={(r, 0): IDX for r in range(5)}))
o.append(sides(96, 862, 1728, [("삭제 요청을 며칠 안에 처리할지", "회사의 개인정보 처리 기준과 적용되는 법에 따라 달라요. 담당 부서에 확인하고 그 기한을 알림 기준으로 써요.", LIM, 2)], 40, 32))
d.save("work", o, "연습 코드를 회사에서 쓰려면 다섯 가지를 더해요. 앞의 두 줄은 방금 본 실행 방법과 알림이에요. 세 번째 줄은 삭제 요청이에요. 고객이 정보를 지워 달라고 하면 원본과 색인뿐 아니라, 답변을 저장한 기록이나 캐시, 백업에도 같은 내용이 남아 있는지 확인해야 해요. 며칠 안에 지워야 하는지는 회사의 기준과 적용되는 법에 따라 다르니 담당 부서에 물어봐요. 네 번째는 권한이에요. 검색만 하는 서버에는 읽기만 되는 데이터베이스 계정을 줘요. 마지막 줄은 조각이 많아졌을 때예요. HNSW 인덱스를 만들고 권한이 적은 사용자로 검색해서 개수가 모자라지 않은지 봐요.")

o = d.page("choose", E6, "문서의 양과 바뀌는 속도로 방법을 골라요")
CH_ = [("모두 다시 넣기", "문서가 수십 개이고 하루에 한 번만 바뀔 때", "코드가 짧고 옛 조각이 남지 않아요", "문단 하나만 고쳐도 전체를 임베딩해요", SLATE), ("비교해서 바뀐 것만", "문서가 많거나 하루에도 여러 번 바뀔 때", "임베딩이 적고, 바뀐 기록이 남아요", "비교, 잠금, 멈추는 조건을 직접 테스트해요", OK),
       ("라이브러리, 관리형 서비스", "비교 코드를 직접 관리하기 어려울 때", "비교하는 코드를 만들지 않아도 돼요", "지운 문서와 권한을 어떻게 처리하는지 확인해요", SRC), ("색인에 넣지 않기", "재고, 가격, 주문 상태처럼 몇 초 만에 바뀔 때", "언제나 지금 값을 보여 줘요", "질문마다 데이터베이스를 조회하는 코드가 필요해요", LIM)]
o += [T(96, 204, "방법", 27, SUB), T(520, 204, "알맞은 때", 27, SUB), T(1150, 204, "장점과 단점", 27, SUB), line(96, 248, 1728)]
for k, (h, w_, g_, b_, col) in enumerate(CH_):
    y = 270 + k * 134
    at = rise(1 + k)
    o += [T(96, y + 20, h, 32, col, attrs=at), T(520, y + 20, w_, 29, INK, 590, attrs=at, weight=400), T(1150, y, g_, 28, OK, attrs=at), T(1150, y + 46, b_, 28, BAD, attrs=at), line(96, y + 112, 1728)]
o.append(sides(96, 836, 1728, [("LangChain의 index()도 해시로 비교해요", "incremental 방식은 통째로 없어진 문서의 조각을 남겨요. full 방식은 목록에 없는 것을 모두 지우니 전체 목록을 넘겨야 해요.", IDX, 5)], 40, 31))
d.save("choose", o, "문서가 얼마나 많고 얼마나 자주 바뀌는지로 방법을 골라요. 문서가 수십 개이고 하루에 한 번만 바뀌면 트랜잭션 안에서 모두 다시 넣어도 돼요. 이때도 원본이 비었을 때 멈추는 조건은 필요해요. 문서가 많거나 자주 바뀌면 오늘 만든 방법을 써요. LangChain의 index 함수도 해시를 기록해 두고 같은 일을 하는데, 정리 방식을 고르기 전에 지운 문서를 어떻게 처리하는지 확인해야 해요. 재고나 가격처럼 계속 바뀌는 값은 색인에 넣지 않아요. 질문을 받을 때 도구 호출로 데이터베이스에서 조회하면 언제나 지금 값을 답할 수 있어요.")

d.trouble([("문서를 고쳤는데 옛 답이 나와요", "색인을 고치지 않았어요", "plan.py로 비교하고 sync.py를 실행해요"), ("relation \"help_chunks\" does not exist", "테이블을 만들지 않았어요", "load_all.py를 먼저 실행해요"), ("KeyError: '공개 범위'", "머리말에 공개 범위가 없어요", "담당자에게 확인하고 적어요"),
           ("…개가 지워질 뻔해서 멈췄어요", "원본 폴더가 비었거나 많이 지웠어요", "맞게 지웠으면 --force를 붙여요"), ("다른 동기화가 실행 중이라 …", "잠금을 가진 연결이 있어요", "끝날 때까지 기다려요"), ("expected 1024 dimensions, not 768", "벡터의 길이가 다른 모델이에요", "그 길이로 새 테이블을 만들어요"), ("검색 결과가 3개보다 적어요", "거른 뒤에 남은 조각이 모자라요", "WHERE와 iterative scan을 확인해요")],
          "막힐 때 보는 표예요. 답이 이상하면 먼저 plan.py를 실행해서 색인이 원본과 같은지 확인해요. 같은데도 틀렸다면 search.py로 어떤 조각을 찾았는지 봐요. 여기까지 맞으면 프롬프트나 모델의 문제이니 5강과 7강에서 배운 방법으로 찾아요.")
d.recap([("무엇이 바뀌었는지 알 때", "해시와 머리말", "plan.py", SRC), ("반쪽 색인을 막을 때", "트랜잭션", "with conn.transaction():", IDX), ("동시에 실행될 때", "advisory lock", "pg_try_advisory_lock(233)", IDX), ("볼 권한을 확인할 때", "WHERE", "scope = ANY(%(scopes)s)", LIM), ("임베딩 모델을 바꿀 때", "model 열", "채우기, 재기, 바꾸기, 지우기", OK)],
        "내 RAG 프로젝트에서 문서 하나를 고치고 지워 보세요. 봇의 답이 바뀌는 데 얼마나 걸리는지, 지운 내용이 정말 안 나오는지 확인해요.",
        "오늘 만든 것을 언제 쓰는지 정리했어요. 원본과 색인을 비교해서 바뀐 만큼만 고치고, 고치는 일은 한 번에 끝내고, 검색할 때는 이 사용자가 오늘 볼 수 있는 조각만 찾아요. 여러분의 프로젝트에서도 문서를 하나 고친 다음 답이 바뀌는지 확인해 보세요. PDF나 한글 문서에서 글을 꺼내는 방법은 AX 웹 강의의 문서 수집·파싱과 인덱스 갱신에서 이어서 볼 수 있어요.", head="해 볼 일")
d.cheatsheet("문서가 바뀔 때 색인 맞추기", ("동기화하기", SRC, [("sha256()", "글이 같은지 확인"), ("make_plan()", "새것, 바뀐 것, 그대로, 지워진 것"), ("get_vectors()", "해시가 같은 벡터 다시 쓰기"), ("conn.transaction()", "모두 저장하거나 모두 취소"), ("pg_try_advisory_lock", "한 번에 하나만 실행"), ("check.py", "원본에 없는 조각 0개")]),
             ("검색하기", OK, [("scope = ANY(…)", "로그인한 사용자의 역할로 정한 범위"), ("starts_on, ends_on", "오늘 적용되는 규정만"), ("model = …", "한 모델의 벡터만"), ("hash가 같은 조각", "검색 결과에서 하나만"), ("iterative_scan", "거른 뒤 모자라면 더 찾기"), ("eval_rules.py", "새 규정은 있고 옛 규정은 없게")]),
             "왼쪽은 색인을 고칠 때, 오른쪽은 검색할 때 확인할 것이에요. RAG를 붙인 서비스를 운영하기 전에 양쪽을 하나씩 확인하고, 문서를 하나 고쳐서 답이 바뀌는지까지 봐요.", kw=(330, 330))
d.finish(ORDER, [("Chat", BAD, "옛 규정으로 답하는 봇", "stale", "map"), ("Search", SRC, "원본과 색인 비교하기", "header", "again"), ("Database", IDX, "한 번에 바꾸고 사고 막기", "stopeach", "lock"),
                 ("Lock", LIM, "볼 수 있는 문서만 찾기", "leak", "hnsw"), ("Settings", INK, "임베딩 모델 바꾸기", "mix", "swap"), ("CheckCircle", OK, "맞는지 확인하기", "check", "choose")],
         "여섯 파트로 진행해요. 먼저 봇이 없앤 규정으로 답하는 문제를 만들어 보고, 두 번째 파트에서 원본과 색인을 비교해 바뀐 만큼만 고쳐요. 세 번째 파트에서는 중간에 꺼지거나 두 번 실행되는 경우를 막아요. 네 번째 파트에서는 사용자가 볼 수 있는 문서만 찾게 하고, 다섯 번째 파트에서는 임베딩 모델을 바꿔요. 마지막으로 색인과 답이 맞는지 검사하는 방법을 봐요.")

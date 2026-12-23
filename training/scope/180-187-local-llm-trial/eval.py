"""d3와 qwen3 4b를 같은 한국어 문의로 재요. 패키지는 필요 없어요.
실행: python3 eval.py 방식 [그림 폴더]
방식: d3-ko, d3-en, d3-rev(선택지 순서 뒤집기), qwen, qwen-rev, image
주소는 OLLAMA 환경 변수로 바꿔요(기본 http://127.0.0.1:11434).
"""
import base64, json, os, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
URL = os.environ.get("OLLAMA", "http://127.0.0.1:11434")
D3, QWEN = os.environ.get("D3", "d3:2b"), "qwen3:4b-instruct-2507-q4_K_M"
data = json.loads((HERE / "cases.json").read_text())
KO = data["labels"]
EN = {"배송": ("shipping", "Delivery status, arrival date, address change, late or lost parcel"),
      "교환": ("exchange", "Customer wants to swap a received item for another or a new one"),
      "결제": ("payment", "Payment errors, double charges, refunds, receipts, discounts and coupons"),
      "기타": ("other", "Anything that does not fit the other three")}

def post(path, body):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        out = json.load(urllib.request.urlopen(req, timeout=100))
    except urllib.error.HTTPError as e:
        sys.exit(f"{e.code} {e.read().decode()[:500]}")
    return out, time.perf_counter() - start

def d3(text, mode):
    if mode == "d3-en":
        crit, back = dict(EN.values()), {v[0]: k for k, v in EN.items()}
        ask = "Which category fits this customer inquiry?"
    else:
        items = list(KO.items())[::-1] if mode == "d3-rev" else list(KO.items())
        crit, back, ask = dict(items), {k: k for k in KO}, "이 손님 문의는 어느 분류에 맞나요?"
    out, sec = post("/v1/systemone", {"model": D3, "state": text, "questions": {
        "label": {"type": "choice", "instructions": ask, "criteria": crit}}})
    a = out["answers"]["label"]
    return back[a["choice"]], a["probabilities"][a["choice"]], sec

def qwen(text, mode):
    items = list(KO.items())[::-1] if mode == "qwen-rev" else list(KO.items())
    guide = "\n".join(f"- {k}: {v}" for k, v in items)
    out, sec = post("/api/chat", {"model": QWEN, "stream": False, "options": {"temperature": 0, "num_ctx": 4096},
        "format": {"type": "object", "properties": {"label": {"type": "string", "enum": [k for k, _ in items]}}, "required": ["label"]},
        "messages": [{"role": "user", "content": f"이 손님 문의는 어느 분류에 맞나요?\n{guide}\n\n문의: {text}"}]})
    return json.loads(out["message"]["content"])["label"], None, sec

FLOWER, FALLS = "사진에 꽃이 있나요?", "사진에 폭포가 있나요?"
TORN, RECEIPT = "상자가 찢어지거나 구멍이 났나요?", "이 그림은 영수증인가요?"
REFUND = "환불이 끝났다는 표시가 있나요?"
IMAGES = [("IMG_0001.jpg", FLOWER, True), ("IMG_0001.jpg", FALLS, False), ("IMG_0002.jpg", FLOWER, False),
    ("IMG_0002.jpg", FALLS, False), ("IMG_0003.jpg", FALLS, True), ("IMG_0003.jpg", FLOWER, False),
    ("IMG_0004.jpg", FLOWER, False), ("IMG_0005.jpg", FALLS, True), ("IMG_0006.jpg", FLOWER, True),
    ("IMG_0006.jpg", FALLS, False), ("box_ok.png", TORN, False), ("box_torn.png", TORN, True),
    ("box_ok.png", RECEIPT, False), ("receipt_cafe.png", RECEIPT, True), ("receipt_refund.png", RECEIPT, True),
    ("receipt_cafe.png", REFUND, False), ("receipt_refund.png", REFUND, True)]
TOTALS = [("receipt_cafe.png", "14,000원"), ("receipt_refund.png", "15,000원")]

def image(folder):
    rows = []
    def ask(name, q):
        b64 = base64.b64encode((Path(folder) / name).read_bytes()).decode()
        out, sec = post("/v1/systemone", {"model": D3, "state": "손님이 보낸 그림이에요.", "images": [b64], "questions": {"q": q}})
        return out["answers"]["q"], sec
    for name, q, want in IMAGES:
        a, sec = ask(name, {"type": "noul", "instructions": q})
        rows.append([name, q, want, a["noul"] >= 0.5, a["noul"], sec])
    for name, want in TOTALS:
        a, sec = ask(name, {"type": "choice", "instructions": "영수증의 합계는 얼마인가요?",
            "criteria": {k: f"합계가 {k}" for k in ("9,000원", "14,000원", "15,000원", "19,000원")}})
        rows.append([name, "합계", want, a["choice"], a["probabilities"][a["choice"]], sec])
    return rows

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "image":
        rows = image(sys.argv[2])
    else:
        fn = qwen if mode.startswith("qwen") else d3
        fn("준비 요청이에요.", mode)  # 모델을 불러오는 시간은 빼요
        rows = [[lv, t, want, *fn(t, mode)] for lv, want, t in data["cases"]]
    tag = mode if D3 == "d3:2b" or mode.startswith("qwen") else mode.replace("d3", D3.replace(":", "-"))
    (HERE / f"result-{tag}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0) + "\n")
    ok = [r[2] == r[3] for r in rows]
    secs = sorted(r[5] for r in rows)
    print(f"{tag}: {sum(ok)}/{len(ok)}  중앙값 {secs[len(secs)//2]:.2f}초")
    for lv in ("쉬움", "헷갈림"):
        g = [r[2] == r[3] for r in rows if r[0] == lv]
        if g: print(f"  {lv} {sum(g)}/{len(g)}")
    for r, good in zip(rows, ok):
        if not good: print("  틀림", r[1] if mode != "image" else r[:2], "| 정답", r[2], "| 답", r[3], "|", r[4] if r[4] is None else round(r[4], 3))

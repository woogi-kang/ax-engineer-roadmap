"""덱(slides/*.html, deck.json)과 챕터 README에서 쪽 번호, 장 제목, 파트를 찾아 주는 도구예요.
build_python.py, build_sql.py, build_replay.py가 같이 써요."""
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def _text(s):
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</p>|</div>|</li>|</tr>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s)


class Deck:
    def __init__(self, chapter):
        self.chapter = chapter
        base = os.path.join(ROOT, chapter, "slides")
        order = json.load(open(os.path.join(base, "deck.json")))["order"]
        self.pages = []
        for i, sid in enumerate(order):
            raw = open(os.path.join(base, sid + ".html"), encoding="utf8").read()
            # 발표자 노트(aside)는 장 화면이 아니라서 빼요.
            body = re.sub(r"<aside[\s\S]*?</aside>", "", raw)
            m = re.search(r'<h[12][^>]*id="title"[^>]*>([\s\S]*?)</h[12]>', body) or re.search(r"<h[12][^>]*>([\s\S]*?)</h[12]>", body)
            title = re.sub(r"\s+", " ", _text(m.group(1))).strip() if m else ""
            lines = [re.sub(r"\s+", " ", l).strip() for l in _text(body).split("\n")]
            self.pages.append({"no": i + 1, "id": sid, "title": title, "lines": [l for l in lines if l], "flat": re.sub(r"\s+", "", _text(body))})
        self.parts = parts_of(chapter)

    def find(self, code, start=1):
        """코드 줄이 모두 보이는 첫 쪽(start쪽부터). 없으면 None"""
        want = [re.sub(r"\s+", "", l) for l in code.split("\n") if l.strip()]
        if not want:
            return None
        for p in self.pages:
            if p["no"] < start:
                continue
            if all(w in p["flat"] for w in want):
                return p
        return None

    def best(self, name, code, out=(), near=None):
        """칸의 코드와 화면이 가장 많이 보이는 쪽. 없으면 None
        첫 줄만 보면 uv run main.py나 BEGIN;처럼 여러 쪽에 나오는 줄 때문에 엉뚱한 쪽이 걸려요.
        그래서 코드와 출력의 모든 줄을 보고, 한 쪽에만 나오는 줄일수록 크게 쳐요.
        장 이름이 칸 이름과 같으면(칸 vol, 장 vol이나 x-vol) 그 장이 먼저예요.
        near(앞 칸이 나온 쪽)를 주면, 비슷하게 맞는 쪽이 여럿일 때 거기서 가장 가까운 쪽을 골라요."""
        want = {}
        for lines, weight in ((code, 2), (out, 1)):
            for line in lines:
                key = re.sub(r"\s+", "", line)
                if len(re.findall(r"\w", key)) > 1:
                    want[key] = max(weight, want.get(key, 0))
        seen = {k: sum(k in p["flat"] for p in self.pages) for k in want}
        score = {p["no"]: sum(w / seen[k] for k, w in want.items() if k in p["flat"]) for p in self.pages}
        hit = [p for p in self.pages if score[p["no"]]]
        # 표지와 한 장 요약은 다른 쪽에 없을 때만 골라요
        hit = [p for p in hit if not re.match(r"cover|toc|cheat", p["id"])] or hit
        if not hit:
            return None
        top = max(score[p["no"]] for p in hit)
        own = [p for p in hit if name in (p["id"], p["id"].split("-", 1)[-1]) and score[p["no"]] >= top * 0.3]
        good = [p for p in hit if score[p["no"]] >= top * 0.7]
        return (own or sorted(good, key=lambda p: (abs(p["no"] - near) if near else 0, -score[p["no"]], p["no"])))[0]

    def page(self, no):
        return self.pages[no - 1] if no and 0 < no <= len(self.pages) else None

    def part(self, no):
        for pt in self.parts:
            if pt["from"] <= no <= pt["to"]:
                return pt["name"]
        return ""


def parts_of(chapter):
    md = open(os.path.join(ROOT, chapter, "README.md"), encoding="utf8").read()
    sec = next((s for s in re.split(r"^## ", md, flags=re.M) if s.startswith("구성")), "")
    out = []
    for line in sec.split("\n"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not re.search(r"\d", cells[1]) or set(cells[1]) <= set("-: "):
            continue
        nums = [int(x) for x in re.findall(r"\d+", cells[1])]
        out.append({"name": cells[0], "from": nums[0], "to": nums[-1] if len(nums) > 1 else nums[0]})
    return out


def write(chapter, data):
    """practice.json을 써요. 전에 적어 둔 diff 메모(같은 id, 같은 코드)는 그대로 옮겨요."""
    p = os.path.join(ROOT, chapter, "practice.json")
    if os.path.exists(p) and "--force" not in sys.argv:
        raise SystemExit(f"{chapter}: 이미 practice.json이 있어요. 손으로 넣거나 고친 칸이 지워지니, 처음부터 다시 만들 때만 --force를 붙여요")
    if os.path.exists(p):
        old = {c["id"]: c for c in json.load(open(p, encoding="utf8")).get("cells", [])}
        for c in data["cells"]:
            o = old.get(c["id"])
            if o and o.get("diff") and o.get("code") == c.get("code"):
                c["diff"] = o["diff"]
    with open(p, "w", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return p

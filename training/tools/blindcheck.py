"""A rough layout check for slides/*.html on a machine without a browser.

It reads the absolutely placed boxes on each slide (left, top, width, height from the inline style; a text's height
estimated from its font size and length) and prints
  - boxes that reach within 40px of the slide edge or leave it,
  - two texts that overlap,
  - a text that straddles the edge of a card (half in, half out).
It is an estimate. The real checks are tools/check.js, tools/boxcheck.js and looking at every slide at 1920x1080.

Usage: python3 tools/blindcheck.py <lesson>/slides
"""

import math
import os
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llmdeck import sw, tw  # noqa: E402

NUM = re.compile(r"(-?\d+(?:\.\d+)?)px")


def sty(s, k):
    m = re.search(r"(?:^|;)\s*" + re.escape(k) + r"\s*:\s*([^;]+)", s or "")
    return m.group(1).strip() if m else None


def px(v):
    m = NUM.match(v or "")
    return float(m.group(1)) if m else None


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.items, self.depth = [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("br", "img", "path", "rect"):
            return
        st = a.get("style", "")
        node = {"tag": tag, "style": st, "text": "", "abs": "position:absolute" in st.replace(" ", ""), "parent_abs": any(n["abs"] for n in self.stack),
                "build": a.get("data-build-in", ""), "id": a.get("id", "")}
        self.stack.append(node)

    def handle_endtag(self, tag):
        if tag in ("br", "img", "path", "rect"):
            return
        while self.stack:
            n = self.stack.pop()
            if self.stack:
                self.stack[-1]["text"] += n["text"]
            if n["abs"] and not n["parent_abs"]:
                self.items.append(n)
            if n["tag"] == tag:
                break

    def handle_data(self, data):
        if self.stack and self.stack[-1]["tag"] != "aside":
            self.stack[-1]["text"] += data


def bbox(n):
    s = n["style"]
    x, y = px(sty(s, "left")), px(sty(s, "top"))
    if x is None or y is None or "translate(-50%" in s:
        return None
    w, h = px(sty(s, "width")), px(sty(s, "height"))
    fs = px(sty(s, "font-size")) or 26
    lh = sty(s, "line-height")
    lhv = px(lh) if lh and lh.endswith("px") else fs * float(lh) if lh and re.match(r"^\d", lh) else fs * 1.4
    text = re.sub(r"\s+", " ", n["text"]).strip()
    mono = "monospace" in s and "Noto Sans KR', Arial" not in s.split("font-family")[1][:30] if "font-family" in s else False
    bold = "font-weight:700" in s or "font-weight:900" in s
    tl = (tw(text, fs) if mono else sw(text, fs, bold)) + (2 * (px((sty(s, "padding") or "0").split()[-1]) or 0) if sty(s, "padding") else 0)
    if w is None:
        w = tl if text else 1
    if h is None:
        lines = 1 if ("nowrap" in s or "pre" in (sty(s, "white-space") or "")) else max(1, math.ceil(tl / max(w, 1)))
        pad = sty(s, "padding")
        ph = 0
        if pad:
            vals = [px(v) or 0 for v in pad.split()]
            ph = vals[0] + (vals[2] if len(vals) > 2 else vals[0])
        h = lines * lhv + ph
    return x, y, w, h, bool(text), text


def check(folder):
    bad = 0
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".html"):
            continue
        prs = P()
        prs.feed(open(os.path.join(folder, f), encoding="utf-8").read())
        boxes = []
        for n in prs.items:
            if n["tag"] in ("section", "svg", "aside"):
                continue
            b = bbox(n)
            if not b:
                continue
            x, y, w, h, has, text = b
            if w <= 2 and h <= 2:
                continue
            boxes.append((n, x, y, w, h, has, text))
        sid = f[:-5]
        for n, x, y, w, h, has, text in boxes:
            if has and (x < 40 or y < 40 or x + w > 1880 or y + h > 1040):
                print(f"{sid}: '{text[:40]}' reaches the edge ({x:.0f},{y:.0f},{x + w:.0f},{y + h:.0f})")
                bad += 1
        texts = [b for b in boxes if b[5] and not (b[3] > 300 and b[4] > 100 and "background" in b[0]["style"])]
        cards = [b for b in boxes if b[5] and b[3] > 300 and b[4] > 100 and "background" in b[0]["style"]]
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                a, b = texts[i], texts[j]
                ox = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                oy = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
                if ox > 6 and oy > 6:
                    print(f"{sid}: '{a[6][:30]}' overlaps '{b[6][:30]}'")
                    bad += 1
        for t in texts:
            for c in cards:
                ox = min(t[1] + t[3], c[1] + c[3]) - max(t[1], c[1])
                oy = min(t[2] + t[4], c[2] + c[4]) - max(t[2], c[2])
                inside = t[1] >= c[1] - 2 and t[2] >= c[2] - 2 and t[1] + t[3] <= c[1] + c[3] + 2 and t[2] + t[4] <= c[2] + c[4] + 2
                if ox > 6 and oy > 6 and not inside:
                    print(f"{sid}: '{t[6][:30]}' straddles the card '{c[6][:24]}'")
                    bad += 1
        for i in range(len(cards)):
            for j in range(i + 1, len(cards)):
                a, b = cards[i], cards[j]
                ox = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                oy = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
                if ox > 6 and oy > 6:
                    print(f"{sid}: two cards overlap '{a[6][:24]}' / '{b[6][:24]}'")
                    bad += 1
    print(f"blindcheck: {bad} findings")
    return bad


if __name__ == "__main__":
    check(sys.argv[1])

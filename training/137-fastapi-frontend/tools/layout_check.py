"""A browser-free layout check for slides/*.html (this build machine has no Chromium; the Mac runs check.js later).

For every element placed directly on a slide (position:absolute) it works out a box from the inline style: left, top,
width and height when given, otherwise the text's estimated size (Noto Sans KR: Hangul 1 em, ASCII 0.56 em; JetBrains
Mono: 0.6 em, Hangul 0.92 em). It reports boxes that leave the safe area (40 px from each edge, and the bottom-right
copyright corner), and big boxes (terminals, editors, browsers, tables, the why bar) that overlap one another.
Usage: python3 tools/layout_check.py slides
"""
import json, os, re, sys
from html.parser import HTMLParser

D = sys.argv[1]
order = json.load(open(os.path.join(D, "deck.json")))["order"]
VOID = {"br", "img", "path", "rect", "input"}


def px(st, k):
    m = re.search(r"(?:^|;)" + k + r":(-?[\d.]+)px", st)
    return float(m.group(1)) if m else None


def tw(s, fs, mono):
    if mono:
        return sum(fs * (0.92 if '가' <= c <= '힣' else 0.6) for c in s)
    return sum(fs * (1.0 if '가' <= c <= '힣' else (0.3 if c == " " else 0.56)) for c in s)


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth, self.items, self.cur, self.in_aside = 0, [], None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "aside":
            self.in_aside = True
        if tag in VOID:
            return
        self.depth += 1
        if self.depth == 2 and tag != "aside":
            self.cur = {"tag": tag, "style": a.get("style", ""), "text": "", "id": a.get("id", ""), "build": a.get("data-build-in", ""),
                        "draw": "data-target" in a or (a.get("data-build-in", "").split(" ")[0] in ("spot", "click", "cursor", "lspot", "zoom", "run"))}

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == "aside":
            self.in_aside = False
        if self.depth == 2 and self.cur is not None:
            self.items.append(self.cur)
            self.cur = None
        self.depth -= 1

    def handle_data(self, data):
        if self.cur is not None and not self.in_aside:
            self.cur["text"] += data


bad = 0
for sid in order:
    pr = P()
    pr.feed(open(os.path.join(D, sid + ".html")).read())
    boxes = []
    for it in pr.items:
        st = it["style"]
        if "position:absolute" not in st or it["tag"] in ("svg", "h2") or it["draw"]:
            continue
        if not it["text"].strip() and it["tag"] == "div" and "<" not in it["text"]:
            continue   # an empty tint, outline or marker drawn over something on purpose
        x, y, w, h = px(st, "left"), px(st, "top"), px(st, "width"), px(st, "height")
        if x is None or y is None:
            continue
        fs = px(st, "font-size") or 24
        mono = "JetBrains" in st
        txt = re.sub(r"\s+", " ", it["text"]).strip()
        pad = px(st, "padding") or 0
        if "transform:translate(-50%,-50%)" in st:
            ww = tw(txt, fs, mono) + 2 * 14
            x, y, w, h = x - ww / 2, y - fs * 0.8, ww, fs * 1.6
        if w is None:
            w = tw(txt, fs, mono) + 2 * (pad or (18 if "border:" in st else 0))
        if h is None:
            lines = 1
            if "white-space:nowrap" not in st and "white-space:pre" not in st and w:
                lines = max(1, int(tw(txt, fs, mono) // max(w, 1)) + 1)
            h = lines * fs * 1.5 + 2 * pad
        big = (h >= 100 and w >= 300) or it["id"] == "why" or (px(st, "width") or 0) >= 800
        boxes.append((x, y, w, h, txt[:40], big, st))
        right, bottom = x + w, y + h
        if x < 40 or y < 30 or right > 1880 or bottom > 1050:
            print(f"{sid}: out of the safe area ({x:.0f},{y:.0f},{w:.0f}x{h:.0f}) {txt[:50]!r}")
            bad += 1
        if right > 1700 and bottom > 1020:
            print(f"{sid}: in the copyright corner ({x:.0f},{y:.0f},{w:.0f}x{h:.0f}) {txt[:50]!r}")
            bad += 1
        if "white-space:nowrap" in st and px(st, "width") and tw(txt, fs, mono) > px(st, "width") + 2:
            print(f"{sid}: text wider than its box ({tw(txt, fs, mono):.0f} > {px(st, 'width'):.0f}) {txt[:50]!r}")
            bad += 1
    bigs = [b for b in boxes if b[5]]
    for i in range(len(bigs)):
        for j in range(i + 1, len(bigs)):
            a, b = bigs[i], bigs[j]
            if a[0] < b[0] + b[2] - 2 and b[0] < a[0] + a[2] - 2 and a[1] < b[1] + b[3] - 2 and b[1] < a[1] + a[3] - 2:
                print(f"{sid}: overlap {a[4]!r} ({a[0]:.0f},{a[1]:.0f},{a[2]:.0f}x{a[3]:.0f}) and {b[4]!r} ({b[0]:.0f},{b[1]:.0f},{b[2]:.0f}x{b[3]:.0f})")
                bad += 1
print(len(order), "slides,", bad, "problems")

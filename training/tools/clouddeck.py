"""Shared parts of the "AWS와 GCP" decks (192~203): the color of each role, reading a recorded run, and the AWS/GCP pair.

Colors, the same on all twelve decks: AWS orange (OR), GCP blue (BL), what stays on my own computer or is my job teal
(TEAL), network, addresses and regions purple (PUR), allowed and correct green (GR), money that leaks, refusals and errors
red (RED), the agent magenta (MAG), files, data and other neutral things slate (SLATE).
"""

import base64
import io
import os
import re

from PIL import Image

from llmdeck import *  # noqa: F401,F403

AWS, GCP, ME, NET, OK, ERR, AGENT, DATA = OR, BL, TEAL, PUR, GR, RED, MAG, SLATE
SUBJECT = "AWS와 GCP"
CREATED = "2026-12-28T06:00:00Z"


def deck(out, title, n):
    return Deck(out, title, subject=SUBJECT, n=n, created=CREATED)


def rows_of(text, **kw):
    """Terminal rows of a recorded run: a line that starts with "$ " is a command, the rest is output."""
    rows = []
    for l in text.rstrip("\n").expandtabs(4).split("\n"):
        rows += [("cmd", l[2:])] if l.startswith("$ ") else out_rows(l, **kw)
    return rows


def flow(rows, w, fs, keep=()):
    """Breaks long rows at spaces, never inside a phrase of keep. The text itself stays."""
    out = []
    for kind, text in rows:
        text, pre = text.rstrip(), "$ " if kind == "cmd" else ""
        cur = ""
        for tok in re.findall("|".join([re.escape(k) for k in keep] + [r"\s+", r"\S+"]), text):
            if cur.strip() and tw(pre + (cur + tok).rstrip(), fs) > w - 52:
                out.append((kind, cur.rstrip()))
                cur, pre, kind = "", "", "cmd2" if kind == "cmd" else kind
                tok = tok.lstrip()
            cur += tok
        out.append((kind, cur.rstrip()))
    return out


def pairs(x, y, w, rows, order=1, first="하는 일", fs=30, rowh=84, c0=0.28):
    """The table of the course: one job a row, its AWS name (orange) and its GCP name (blue)."""
    a = int(w * c0)
    b = (w - a) // 2
    return table(x, y, w, [(first, a), ("AWS", b), ("GCP", b)], rows, fs=fs, rowh=rowh, attrs=STAGGER(order, 70),
                 colors={(r, 1): AWS for r in range(len(rows))} | {(r, 2): GCP for r in range(len(rows))})


def src(here, *path, a=1, b=None):
    """Lines a..b of a real file of the lesson (path from the lesson folder)."""
    with open(os.path.join(here, "..", *path), encoding="utf-8") as f:
        return "\n".join(f.read().rstrip("\n").split("\n")[a - 1:b])


SEEN = " 화면은 2026년 12월 28일에 진짜 콘솔에서 찍었어요. 계정 번호와 프로젝트 이름은 잘라 내거나 가렸어요. 콘솔은 자주 바뀌니 칸의 자리가 조금 달라도 놀라지 말아요."
# screens that only show up after something is switched on; everything was deleted right after
SEEN2 = " 화면은 2026년 12월 30일에 진짜 계정에서 켜서 찍고 바로 지웠어요. 계정 번호와 프로젝트 ID는 잘라 내거나 가렸어요."


class Pic:
    """A cut of a real console screen, tools/out/shots/<name>.png of the lesson, under a one-line label.
    box() takes pixels of the cut picture. Cuts are masked before they come into the repository."""

    def __init__(self, here, name, x, y, w, head, color):
        im = Image.open(os.path.join(here, "out", "shots", name + ".png"))
        self.x, self.y, self.w, self.k = x, y + 56, w, w / im.width
        self.h = round(im.height * self.k)
        self.bottom = self.y + self.h
        self.head, self.color, self.uri = head, color, self._uri(im)

    @staticmethod
    def _uri(im):
        # the base64 text must not spell the old course name by chance; another zlib level changes the bytes, not the picture
        banned = bytes([107, 97, 110, 116]).decode()
        for level in (9, 8, 7, 6, 5, 4):
            b = io.BytesIO()
            im.save(b, "PNG", optimize=(level == 9), compress_level=level)
            enc = base64.b64encode(b.getvalue()).decode()
            if banned not in enc.lower():
                break
        return "data:image/png;base64," + enc

    def html(self, order=None):
        return (p(f"position:absolute;left:{self.x}px;top:{self.y - 54}px;width:{self.w}px;font-size:30px;line-height:1.4;font-weight:700;color:{self.color};white-space:nowrap", self.head, fade(order))
                + f'<img{fade(order)} alt="" src="{self.uri}" style="position:absolute;left:{self.x}px;top:{self.y}px;width:{self.w}px;height:{self.h}px;border-radius:12px;'
                  f'border:2px solid {LINE};box-sizing:border-box">')

    def box(self, order, x0, y0, x1, y1, color=ERR, width=5):
        k = self.k
        return outline(order, self.x + x0 * k, self.y + y0 * k, (x1 - x0) * k, (y1 - y0) * k, color, width, 10)


def points(x, y, w, items, order=1, fs=40, sfs=32, gap=44):
    """Short points next to a picture: a bold line and one line under it. Each item is (head, sub, color)."""
    rows = ""
    for k, (h_, s_, c_) in enumerate(items):
        rows += (f'<div{rise(order + k)} style="display:flex;flex-direction:column;gap:8px">' + p(f"font-size:{fs}px;line-height:1.35;font-weight:700;color:{c_};word-break:keep-all", h_)
                 + p(f"font-size:{sfs}px;line-height:1.45;color:{SUB};word-break:keep-all", s_) + "</div>")
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column;gap:{gap}px">{rows}</div>'

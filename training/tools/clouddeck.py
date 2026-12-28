"""Shared parts of the "AWS와 GCP" decks (192~203): the color of each role, reading a recorded run, and the AWS/GCP pair.

Colors, the same on all twelve decks: AWS orange (OR), GCP blue (BL), what stays on my own computer or is my job teal
(TEAL), network, addresses and regions purple (PUR), allowed and correct green (GR), money that leaks, refusals and errors
red (RED), the agent magenta (MAG), files, data and other neutral things slate (SLATE).
"""

import os
import re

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

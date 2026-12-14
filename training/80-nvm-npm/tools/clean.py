"""Turns the raw pseudo-terminal output saved by demo.py into the lines a terminal ends up showing.
Spinners (npm's ⠙ frames) and progress bars are redrawn in place by the real terminal, so only their last
state is kept. Colors (SGR codes) stay."""
import re

TOK = re.compile(r"\x1b\[([0-9;?]*)([A-Za-z])|\r*\n|\r|[^\x1b\r\n]+|\x1b")


def screen(raw):
    lines, cur = [], ""
    for m in TOK.finditer(raw):
        t = m.group(0)
        if m.group(2):
            code, kind = m.group(1), m.group(2)
            if kind == "m":
                cur += t
            elif kind == "G" and code in ("", "1"):
                cur = re.sub(r"[^\x1b]*$", "", "") or ""  # back to column 1
                cur = ""
            elif kind in ("K", "J"):
                pass  # cleared after a jump to column 1: already empty
            continue
        if t.endswith("\n"):
            lines.append(cur)
            cur = ""
        elif t == "\r":
            cur = ""
        elif t == "\x1b":
            continue
        else:
            cur += t
    if cur.strip():
        lines.append(cur)
    out = [re.sub(r"[⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏]", "", l) for l in lines]
    while out and not re.sub(r"\x1b\[[0-9;]*m", "", out[-1]).strip():
        out.pop()
    return out


def plain(l):
    return re.sub(r"\x1b\[[0-9;]*m", "", l)


if __name__ == "__main__":
    import json, os, sys
    d = json.load(open(os.path.join(os.path.dirname(__file__), "out", "all.json")))
    for k, v in d.items():
        if len(sys.argv) > 1 and k not in sys.argv[1:]:
            continue
        print(f"===== {k}  ({v['cwd']}) $ {v['cmd']}")
        for l in screen(v["out"]):
            print(plain(l))

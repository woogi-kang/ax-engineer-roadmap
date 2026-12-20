"""Writes the small grid sample pages (tools/samples/*.html) the deck screenshots with tools/shots.js.
Every sample is one container with numbered boxes, like the MDN grid guide. Usage: python3 tools/make_samples.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "samples")
os.makedirs(OUT, exist_ok=True)

BASE = """      * {
        box-sizing: border-box;
      }
      body {
        font-family: "Noto Sans KR", sans-serif;
        color: #1d2330;
        margin: 0;
        padding: 24px;
        background: #ffffff;
      }
      .wrap > div {
        background-color: #fde2bf;
        border: 2px solid #e0a35c;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 22px;
        font-weight: 700;
        color: #8a4f00;
      }
"""


def page(name, css, body, title="grid 연습"):
    html = f"""<!doctype html>
<html lang="ko">
  <head>
    <meta charset="UTF-8" />
    <title>{title}</title>
    <style>
{BASE}{css}    </style>
  </head>
  <body>
{body}  </body>
</html>
"""
    open(os.path.join(OUT, name + ".html"), "w").write(html)


def boxes(n, extra=None):
    extra = extra or {}
    rows = []
    for i in range(1, n + 1):
        a = extra.get(i, "")
        rows.append(f"      <div{a}>{i}</div>\n")
    return '    <div class="wrap">\n' + "".join(rows) + "    </div>\n"


def rule(body):
    lines = "".join(f"        {l}\n" for l in body)
    return "      .wrap {\n" + lines + "      }\n"


page("g-block", "", boxes(5))
page("g-grid", rule(["display: grid;"]), boxes(5))
page("g-px", rule(["display: grid;", "grid-template-columns: 200px 200px 200px;"]), boxes(5))
page("g-fr", rule(["display: grid;", "grid-template-columns: 1fr 1fr 1fr;"]), boxes(5))
page("g-2fr", rule(["display: grid;", "grid-template-columns: 2fr 1fr 1fr;"]), boxes(5))
page("g-mix", rule(["display: grid;", "grid-template-columns: 200px 1fr 1fr;"]), boxes(5))
page("g-pct", rule(["display: grid;", "grid-template-columns: 33.3% 33.3% 33.3%;", "gap: 16px;"]), boxes(5))
page("g-frgap", rule(["display: grid;", "grid-template-columns: 1fr 1fr 1fr;", "gap: 16px;"]), boxes(5))
page("g-repeat", rule(["display: grid;", "grid-template-columns: repeat(4, 1fr);", "gap: 16px;"]), boxes(8))
page("g-gap2", rule(["display: grid;", "grid-template-columns: repeat(3, 1fr);", "row-gap: 40px;", "column-gap: 8px;"]), boxes(6))
page("g-flow", rule(["display: grid;", "grid-template-columns: repeat(3, 1fr);", "gap: 16px;"]), boxes(7))
page("g-rows", rule(["display: grid;", "grid-template-columns: repeat(3, 1fr);", "grid-template-rows: 140px 60px;", "gap: 16px;"]), boxes(6))
page("g-span", rule(["display: grid;", "grid-template-columns: repeat(3, 1fr);", "gap: 16px;"]) + "      .big {\n        grid-column: span 2;\n      }\n", boxes(5, {1: ' class="big"'}))
page("g-line", rule(["display: grid;", "grid-template-columns: repeat(3, 1fr);", "gap: 16px;"]) + "      .top {\n        grid-column: 1 / -1;\n      }\n      .mid {\n        grid-column: 2 / 4;\n      }\n", boxes(4, {1: ' class="top"', 3: ' class="mid"'}))

AREAS_CSS = """      .wrap {{
        display: grid;
        grid-template-columns: 1fr 200px;
        grid-template-areas:
{areas}        gap: 16px;
      }}
      .wrap > div {{
        min-height: 80px;
      }}
      .h {{
        grid-area: header;
      }}
      .m {{
        grid-area: main;
        min-height: 200px;
      }}
      .a {{
        grid-area: {aside};
      }}
      .f {{
        grid-area: footer;
      }}
"""
AB = '    <div class="wrap">\n      <div class="h">header</div>\n      <div class="m">main</div>\n      <div class="a">aside</div>\n      <div class="f">footer</div>\n    </div>\n'


def areas(rows, last=";"):
    out = []
    for i, r in enumerate(rows):
        out.append(f'          "{r}"' + (last if i == len(rows) - 1 else "") + "\n")
    return "".join(out)


page("g-areas", AREAS_CSS.format(areas=areas(["header header", "main aside", "footer footer"]), aside="aside"), AB)
page("g-dot", AREAS_CSS.format(areas=areas(["header header", "main aside", "footer ."]), aside="aside"), AB)
page("e-count", AREAS_CSS.format(areas=areas(["header header", "main", "footer footer"]), aside="aside"), AB)
page("e-lshape", AREAS_CSS.format(areas=areas(["header header", "main aside", "main main"]), aside="aside").replace("        grid-area: footer;\n", "        grid-area: footer;\n"), AB)
page("e-typo", AREAS_CSS.format(areas=areas(["header header", "main aside", "footer footer"]), aside="aisde"), AB)
# grid on the child instead of the parent
page("e-child", "      .wrap > div {\n        display: grid;\n        grid-template-columns: repeat(3, 1fr);\n      }\n", boxes(5))
# flex vs grid, same five cards
page("fx-wrap", rule(["display: flex;", "flex-wrap: wrap;", "gap: 16px;"]) + "      .wrap > div {\n        flex: 1;\n        min-width: 200px;\n      }\n", boxes(5))
page("fx-grid", rule(["display: grid;", "grid-template-columns: repeat(3, 1fr);", "gap: 16px;"]), boxes(5))
print("ok")

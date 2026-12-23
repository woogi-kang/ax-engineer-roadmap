"""Writes the small practice pages in tools/samples/ (one idea each). Containers get a dashed blue border and items an
orange fill only so the boxes show on screen; the slides say so. Usage: python3 tools/make_samples.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = """body {
        font-family: "Noto Sans KR", sans-serif;
        line-height: 1.6;
        color: #1d2330;
        margin: 0;
        padding: 24px;
        background: #ffffff;
      }
      * {
        box-sizing: border-box;
      }
      .wrap {
        border: 3px dashed #2459c9;
        margin-bottom: 28px;
      }
      .box {
        background-color: #f7e9cf;
        border: 2px solid #b26a00;
        padding: 8px 16px;
      }
      .cap {
        font-family: monospace;
        font-size: 15px;
        color: #4a5262;
        margin: 0 0 4px;
      }"""


def page(name, title, css, body):
    css = "\n".join("      " + l if l else "" for l in css.strip("\n").split("\n"))
    with open(os.path.join(HERE, "samples", name + ".html"), "w") as f:
        f.write(f"""<!doctype html>
<html lang="ko">
  <head>
    <meta charset="UTF-8" />
    <title>{title}</title>
    <style>
      {BASE}
{css}
    </style>
  </head>
  <body>
{body}
  </body>
</html>
""")


def boxes(names, cls="box", extra=""):
    return "".join(f'<div class="{cls}"{extra}>{n}</div>' for n in names)


THREE = ["커피", "차", "디저트"]
page("row-before", "flex 전", "", f'    <div class="wrap">{boxes(THREE)}</div>')
page("row-after", "flex 후", ".wrap {\n  display: flex;\n}", f'    <div class="wrap">{boxes(THREE)}</div>')
page("stretch", "기본값", ".wrap {\n  display: flex;\n}",
     '    <div class="wrap"><div class="box">커피</div><div class="box">차<br />따뜻하게<br />차갑게</div><div class="box">디저트</div></div>')
page("gap", "gap", ".a .box {\n  margin-right: 24px;\n}\n.a,\n.b {\n  display: flex;\n}\n.b {\n  gap: 24px;\n}",
     f'    <p class="cap">.box {{ margin-right: 24px; }}</p>\n    <div class="wrap a">{boxes(THREE)}</div>\n    <p class="cap">.wrap {{ gap: 24px; }}</p>\n    <div class="wrap b">{boxes(THREE)}</div>')
JV = ["flex-start", "center", "space-between", "flex-end"]
page("justify", "justify-content", "\n".join(f".j{i} {{\n  display: flex;\n  justify-content: {v};\n}}" for i, v in enumerate(JV)),
     "\n".join(f'    <p class="cap">justify-content: {v};</p>\n    <div class="wrap j{i}">{boxes(THREE)}</div>' for i, v in enumerate(JV)))
AV = ["stretch", "flex-start", "center"]
page("align", "align-items", ".wrap {\n  height: 150px;\n}\n" + "\n".join(f".a{i} {{\n  display: flex;\n  gap: 12px;\n  align-items: {v};\n}}" for i, v in enumerate(AV)),
     "\n".join(f'    <p class="cap">align-items: {v};</p>\n    <div class="wrap a{i}"><div class="box">커피</div><div class="box">차<br />두 줄</div><div class="box">디저트</div></div>' for i, v in enumerate(AV)))
page("direction", "flex-direction", ".r,\n.c {\n  display: flex;\n  gap: 12px;\n}\n.c {\n  flex-direction: column;\n}",
     f'    <p class="cap">flex-direction: row; (기본값)</p>\n    <div class="wrap r">{boxes(THREE)}</div>\n    <p class="cap">flex-direction: column;</p>\n    <div class="wrap c">{boxes(THREE)}</div>')
SIX = ["카페라테", "아메리카노", "녹차라테", "초코라테", "바닐라라테", "레몬티"]
page("wrap", "flex-wrap", ".n,\n.w {\n  display: flex;\n  gap: 12px;\n}\n.w {\n  flex-wrap: wrap;\n}\n.box {\n  width: 220px;\n}",
     f'    <p class="cap">flex-wrap: nowrap; (기본값)</p>\n    <div class="wrap n">{boxes(SIX)}</div>\n    <p class="cap">flex-wrap: wrap;</p>\n    <div class="wrap w">{boxes(SIX)}</div>')
page("grow", "flex: 1", ".wrap {\n  display: flex;\n  gap: 12px;\n}\n.g .box {\n  flex: 1;\n}\n.s input {\n  flex: 1;\n}",
     f'    <p class="cap">flex 없음</p>\n    <div class="wrap">{boxes(THREE)}</div>\n    <p class="cap">.box {{ flex: 1; }}</p>\n    <div class="wrap g">{boxes(THREE)}</div>\n'
     '    <p class="cap">input { flex: 1; }</p>\n    <div class="wrap s"><input type="text" placeholder="메뉴 찾기" /><button>찾기</button></div>')
LI = "".join(f"<li>{n}</li>" for n in ["홈", "소개", "연락처"])
page("err-child", "자식에 건 flex", ".a li {\n  display: flex;\n}\n.b {\n  display: flex;\n}",
     f'    <p class="cap">li {{ display: flex; }}</p>\n    <ul class="wrap a">{LI}</ul>\n    <p class="cap">ul {{ display: flex; }}</p>\n    <ul class="wrap b">{LI}</ul>')
page("err-center", "가운데", ".wrap {\n  display: flex;\n  align-items: center;\n}\n.t {\n  height: 160px;\n}",
     f'    <p class="cap">height 없음</p>\n    <div class="wrap">{boxes(THREE)}</div>\n    <p class="cap">height: 160px;</p>\n    <div class="wrap t">{boxes(THREE)}</div>')
page("err-typo", "철자", ".a {\n  display: flex;\n  justify-contents: center;\n}\n.b {\n  display: flex;\n  justify-content: center;\n}",
     f'    <p class="cap">justify-contents: center;</p>\n    <div class="wrap a">{boxes(THREE)}</div>\n    <p class="cap">justify-content: center;</p>\n    <div class="wrap b">{boxes(THREE)}</div>')
page("err-column", "column", ".wrap {\n  display: flex;\n  flex-direction: column;\n  gap: 8px;\n}\n.a {\n  justify-content: center;\n}\n.b {\n  align-items: center;\n}",
     f'    <p class="cap">justify-content: center;</p>\n    <div class="wrap a">{boxes(THREE)}</div>\n    <p class="cap">align-items: center;</p>\n    <div class="wrap b">{boxes(THREE)}</div>')
print("samples done")

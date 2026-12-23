"""Writes the CSS stages of chapter 64 (tools/stages/s0.css to s5.css) and the finished example files (examples/).
s0 is where chapter 63 ended (tools/start). Each later stage adds one step of this chapter; s5 is the finished page.
Usage: python3 tools/make_stages.py"""
import os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VP = '    <meta charset="UTF-8" />\n    <meta name="viewport" content="width=device-width, initial-scale=1.0" />'

def rd(p):
    return open(os.path.join(HERE, p)).read()

def R(css, a, b):
    """str.replace that fails loudly when the 63 end file changed shape."""
    assert a in css, "not found in start file:\n" + a
    return css.replace(a, b)

def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)

# ---------- profile ----------
s0 = rd("start/profile/style.css")
IMG = """
/* 11강: 그림이 화면보다 커지지 않게 */
img {
  max-width: 100%;
  height: auto;
}
"""
REM = """
/* 11강: 글자 크기를 rem으로 */
h1 {
  font-size: 2.5rem;
}
h2 {
  font-size: 1.75rem;
}
.hello {
  font-size: 1.25rem;
}
"""
M600 = """
/* 11강: 600px 이상 (태블릿) */
@media (width >= 600px) {
  .intro {
    flex-direction: row;
    align-items: center;
  }
  .cards {
    grid-template-columns: repeat(2, 1fr);
  }
}
"""
M900 = """
/* 11강: 900px 이상 (컴퓨터) */
@media (width >= 900px) {
  .cards {
    grid-template-columns: repeat(3, 1fr);
  }
  body {
    grid-template-columns: 1fr 260px;
    grid-template-areas:
      "header header"
      "main aside"
      "footer footer";
  }
}
"""

def mobile(css):
    """63's rules rewritten for a phone first: one column everywhere (64-3)."""
    css = R(css, """.intro {
  display: flex;
  align-items: center;""", """.intro {
  display: flex;
  flex-direction: column;
  align-items: flex-start;""")
    css = R(css, """  grid-template-columns: repeat(3, 1fr);
  gap: 16px;""", """  grid-template-columns: 1fr;
  gap: 16px;""")
    css = R(css, """  grid-template-columns: 1fr 260px;
  grid-template-areas:
    "header header"
    "main aside"
    "footer footer";""", """  grid-template-columns: 1fr;
  grid-template-areas:
    "header"
    "main"
    "aside"
    "footer";""")
    return css

STAGES = {
    "s0": s0,
    "s1": s0 + IMG,
    "s2": s0 + IMG + REM,
    "s3": mobile(s0) + IMG + REM,
    "s4": mobile(s0) + IMG + REM + M600,
    "s5": mobile(s0) + IMG + REM + M600 + M900,
}
for k, v in STAGES.items():
    put(os.path.join(HERE, "stages", k + ".css"), v)
put(os.path.join(ROOT, "examples/profile/style.css"), STAGES["s5"])
put(os.path.join(ROOT, "examples/profile/index.html"), R(rd("start/profile/index.html"), '    <meta charset="UTF-8" />', VP))
shutil.copytree(os.path.join(HERE, "start/profile/images"), os.path.join(ROOT, "examples/profile/images"), dirs_exist_ok=True)

# ---------- cafe ----------
c0 = rd("start/cafe-site/style.css")
MENU3 = """  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}"""
MENU1 = """  grid-template-columns: 1fr;
  gap: 16px;
}"""
PICK = """/* 10강: 오늘의 추천은 두 칸, 페이지 틀 */
.pick {
  grid-column: span 2;
}
"""
c = R(c0, MENU3, MENU1)
c = R(c, PICK, "/* 10강: 페이지 틀 */\n")
c = R(c, """  grid-template-columns: 1fr 260px;
  grid-template-areas:
    "header header"
    "main aside"
    "footer footer";""", """  grid-template-columns: 1fr;
  grid-template-areas:
    "header"
    "main"
    "aside"
    "footer";""")
c = R(c, """header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}""", """header {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}""")
C_END = """
/* 11강: 화면 크기 맞추기 */
img {
  max-width: 100%;
  height: auto;
}
@media (width >= 600px) {
  header {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }
  .menu-list {
    grid-template-columns: repeat(2, 1fr);
  }
  .pick {
    grid-column: span 2;
  }
}
@media (width >= 900px) {
  .menu-list {
    grid-template-columns: repeat(3, 1fr);
  }
  body {
    grid-template-columns: 1fr 260px;
    grid-template-areas:
      "header header"
      "main aside"
      "footer footer";
  }
}
"""
put(os.path.join(HERE, "stages/cafe-s0.css"), c0)
# the trap: .pick keeps span 2 on a phone, where the grid has only one column
put(os.path.join(HERE, "stages/cafe-trap.css"), R(c, "/* 10강: 페이지 틀 */\n", PICK) + R(C_END, """  .pick {
    grid-column: span 2;
  }
""", ""))
put(os.path.join(HERE, "stages/cafe-s1.css"), c + C_END)
put(os.path.join(ROOT, "examples/cafe-site/style.css"), c + C_END)
put(os.path.join(ROOT, "examples/cafe-site/index.html"), R(rd("start/cafe-site/index.html"), '    <meta charset="UTF-8" />', VP))
shutil.copytree(os.path.join(HERE, "start/cafe-site/images"), os.path.join(ROOT, "examples/cafe-site/images"), dirs_exist_ok=True)
print("stages:", ", ".join(sorted(os.listdir(os.path.join(HERE, "stages")))))

# ---------- mistakes (part 5) and the auto-fit page ----------
ERR = {
    # the @media blocks written above the phone rules: the later phone rules win
    "err-order": M600 + M900 + "\n" + mobile(s0) + IMG + REM,
    "err-unit": R(STAGES["s5"], "(width >= 900px)", "(width >= 900)"),
    "err-reverse": R(STAGES["s5"], "(width >= 900px)", "(width <= 900px)"),
}
for k, v in ERR.items():
    put(os.path.join(HERE, "stages", k + ".css"), v)
put(os.path.join(HERE, "stages/cafe-autofit.css"), R(R(R(c + C_END, """  .menu-list {
    grid-template-columns: repeat(2, 1fr);
  }
  .pick {
    grid-column: span 2;
  }
""", ""), """  .menu-list {
    grid-template-columns: repeat(3, 1fr);
  }
""", ""), """  grid-template-columns: 1fr;
  gap: 16px;
}""", """  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}"""))

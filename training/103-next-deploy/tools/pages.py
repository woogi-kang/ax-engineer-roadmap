"""Writes the next-cafe states deck 103 shows into tools/pages/NAME/ (app/, components/, data/ as the student types them).
tools/demo.js copies each state over the project 95 made and runs dev, build, start and Vercel's builder on it.

start (tools/start/) is the end of 100, 101 and 102 together (getMenus and Notice with "use cache", the revalidate routes) on top of 99
the kiosk page) with the menu server's address moved into MENU_API_URL (.env.local), as 102 does.
typeerr is the trap of 96 coming back: `m.id === id` compares a number with a string. The dev server still draws the
page, `npm run build` stops at the type check."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
S = {}
BASE = {}
for root, _, fs_ in os.walk(START):
    for f in fs_:
        full = os.path.join(root, f)
        BASE[os.path.relpath(full, START)] = open(full, "rb").read()
assert b"process.env.MENU_API_URL" in BASE["data/menus.ts"]


def st(name, files):
    f = dict(BASE)
    f.update(files)
    S[name] = f


st("start", {})
DET = BASE["app/menu/[id]/page.tsx"].decode()
assert "m.id === Number(id)" in DET
i_ = DET.rindex("m.id === Number(id)")   # the page, not generateMetadata (101)
st("typeerr", {"app/menu/[id]/page.tsx": (DET[:i_] + "m.id === id" + DET[i_ + len("m.id === Number(id)"):]).encode()})

for name, files in S.items():
    for p_, body in files.items():
        full = os.path.join(OUT, name, p_)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "wb").write(body)
print(len(S), "states")

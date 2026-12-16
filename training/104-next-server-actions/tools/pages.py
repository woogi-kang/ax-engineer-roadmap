"""Writes the next-cafe states deck 104 shows into tools/pages/NAME/ (app/, components/, data/ as the student types them).
tools/demo.js copies each state over a next-cafe (the project 95 made, with 102's next.config.ts and public/images) and runs
the dev server on it.

start (tools/start/) is the end of 104: data/menus.json moved from the python server, readFile and writeFile in
data/menus.ts, app/admin/actions.ts with "use server" and createMenu, app/admin/page.tsx with <form action={createMenu}>.
The other states change one thing each, the way the deck does:
  formlog     three console.log lines in createMenu (what formData.get gives)
  noupdate    updateTag("menus") left out
  redirect    redirect(`/menu/${menu.id}`) after updateTag
  redirorder  redirect first, updateTag under it (never runs)
  nouse       "use server" left out of actions.ts
  noasync     async left out of createMenu
  noname      the price input without name="price"
  routeupd    updateTag in 100's /api/revalidate/menus route
Usage: python3 tools/pages.py"""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
BASE = {}
for root, _, fs_ in os.walk(START):
    for f in fs_:
        full = os.path.join(root, f)
        BASE[os.path.relpath(full, START)] = open(full, "rb").read()

ACT = BASE["app/admin/actions.ts"].decode()
PAGE = BASE["app/admin/page.tsx"].decode()
ROUTE = BASE["app/api/revalidate/menus/route.ts"].decode()
assert '"use server";' in ACT and "updateTag(\"menus\");" in ACT and "export async function createMenu" in ACT
S = {"start": {}}


def act(s):
    return {"app/admin/actions.ts": s.encode()}


S["formlog"] = act(ACT.replace('  const price = Number(formData.get("price"));\n',
                               '  const price = Number(formData.get("price"));\n'
                               '  console.log(formData.get("name"), typeof formData.get("price"));\n'
                               '  console.log(formData.get("size"));\n'
                               '  console.log(Object.fromEntries(formData));\n'))
S["noupdate"] = act(ACT.replace('import { updateTag } from "next/cache";\n', "").replace('  updateTag("menus");\n', ""))
REDIR = ('"use server";\n\nimport { updateTag } from "next/cache";\nimport { redirect } from "next/navigation";\nimport { addMenu } from "@/data/menus";\n\n'
         'export async function createMenu(formData: FormData) {\n  const name = String(formData.get("name"));\n  const price = Number(formData.get("price"));\n'
         '  const menu = await addMenu(name, price);\n%s}\n')
S["redirect"] = act(REDIR % '  updateTag("menus");\n  redirect(`/menu/${menu.id}`);\n')
S["redirorder"] = act(REDIR % '  redirect(`/menu/${menu.id}`);\n  updateTag("menus");\n')
S["nouse"] = act(ACT.replace('"use server";\n\n', ""))
S["noasync"] = act(ACT.replace("export async function", "export function").replace("  await addMenu(", "  addMenu("))
S["noname"] = {"app/admin/page.tsx": PAGE.replace('          name="price"\n', "").encode()}
S["routeupd"] = {"app/api/revalidate/menus/route.ts": ROUTE.replace("revalidateTag", "updateTag").replace('updateTag("menus", { expire: 0 });', 'updateTag("menus");').encode()}

for name, files in S.items():
    f = dict(BASE)
    f.update(files)
    if name != "start":
        assert any(f[k] != BASE[k] for k in files), name
    for p_, body in f.items():
        full = os.path.join(OUT, name, p_)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "wb").write(body)
print(len(S), "states")

"""Copies the real outputs of one capture run into tools/out (res.json and shots/) and the code the slides show into
tools/pages.

Usage (chapter folder): python3 tools/collect.py <captures folder> [<next-cafe clone>]
The captures folder is what tools/capture/run.sh leaves behind: t/*.json and t/*.txt outputs, shots/*.png (1000 css px
wide, 2x). The run used ports 3120, 8380, 9399 and 4300 so it could sit beside other lectures; every text is rewritten
to the class ports (3000, 8080, 9099, 4000) here. Nothing secret is in the outputs (the emulator needs no real key),
but a private key or an ID token would be cut to its first characters by mask() all the same.
With a clone path, tools/pages/f119 and tools/pages/f120 are refreshed from the tags; the variants and the practice
scripts come from tools/variants and tools/practice.
"""
import json, os, re, shutil, subprocess, sys
from PIL import Image

SRC = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)
PORTS = (("3120", "3000"), ("8380", "8080"), ("9399", "9099"), ("4300", "4000"), ("9180", "9150"))


def mask(s):
    s = re.sub(r"-----BEGIN PRIVATE KEY-----[^\"']*?-----END PRIVATE KEY-----", r"-----BEGIN PRIVATE KEY-----\\nMIIE…", s, flags=re.S)
    s = re.sub(r"eyJ[A-Za-z0-9_-]{6}[A-Za-z0-9._-]{20,}", lambda m: m.group(0)[:10] + "…", s)
    for a, b in PORTS:
        s = re.sub(r"(?<=[:/])" + a + r"\b", b, s)
    return s


def clean(v):
    if isinstance(v, str):
        return mask(v)
    if isinstance(v, list):
        return [clean(x) for x in v]
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items()}
    return v


T = os.path.join(SRC, "t")
res = {}
for f in sorted(os.listdir(T)):
    path = os.path.join(T, f)
    if f.endswith(".json"):
        res[f[:-5]] = clean(json.load(open(path, encoding="utf-8")))
    elif f.endswith(".txt") and f not in ("log.txt", "poll119-dev.txt"):
        res[f[:-4]] = mask(open(path, encoding="utf-8").read().rstrip("\n"))
# the dev server log of the polling run: only the GET /api/orders lines, with the color codes gone
dev = re.sub(r"\x1b\[[0-9;]*m", "", open(os.path.join(T, "poll119-dev.txt"), encoding="utf-8").read())
res["poll119-gets"] = [l.strip() for l in dev.split("\n") if "GET /api/orders" in l]
json.dump(res, open(os.path.join(OUT, "res.json"), "w"), ensure_ascii=False, indent=1)

for f in sorted(os.listdir(os.path.join(SRC, "shots"))):
    if not f.endswith(".png"):
        continue
    im = Image.open(os.path.join(SRC, "shots", f))
    if im.size[1] > 3000:
        # the long /menu page: keep the last card only (the menu added in class)
        h = im.size[1]
        im = im.crop((0, h - 1100, im.size[0], h - 60))
        f = f.replace(".png", "-card.png")
    im.save(os.path.join(OUT, "shots", f), optimize=True)

FILES = ["components/MyOrders.tsx", "components/OrderAdmin.tsx", "components/MenuForm.tsx", "proxy.ts", "lib/auth.ts",
         "firestore.rules", "data/menus.ts", "app/admin/actions.ts", "app/api/orders/route.ts", "app/api/orders/[id]/route.ts",
         "app/admin/orders/page.tsx", "lib/order-api.ts", "scripts/make-admin.mjs"]
PAGES = os.path.join(HERE, "pages")
if len(sys.argv) > 2:
    for tag in ("f119", "f120"):
        for f in FILES:
            r = subprocess.run(["git", "-C", sys.argv[2], "show", f"{tag}:{f}"], capture_output=True, text=True)
            if r.returncode:
                continue
            dst = os.path.join(PAGES, tag, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w").write(r.stdout)
for name in os.listdir(os.path.join(HERE, "variants")):
    shutil.copytree(os.path.join(HERE, "variants", name), os.path.join(PAGES, name), dirs_exist_ok=True)
shutil.copytree(os.path.join(HERE, "practice"), os.path.join(PAGES, "practice"), dirs_exist_ok=True)
print(len(res), "outputs,", len(os.listdir(os.path.join(OUT, "shots"))), "shots")

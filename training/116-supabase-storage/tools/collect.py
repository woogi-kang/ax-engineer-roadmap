"""Copies the real outputs of one capture run into tools/out (res.json and shots/).

Usage (chapter folder): python3 tools/collect.py <captures folder>
The captures folder is what tools/capture/CAPTURE.md leaves behind: *.txt outputs and shots/*.png (1000 css px wide, 2x).
Signed-URL tokens are cut to their first characters here, so no full token reaches the slides or the README.
"""
import json, os, re, shutil, sys
from PIL import Image

SRC = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)


def mask(s):
    s = re.sub(r"token=([A-Za-z0-9_-]{10})[A-Za-z0-9._-]+", r"token=\1…", s)
    s = re.sub(r"sb_publishable_[A-Za-z0-9_-]+", "sb_publishable_…", s)
    s = re.sub(r"sb_secret_[A-Za-z0-9_-]+", "sb_secret_…", s)
    return s


res = {}
for f in sorted(os.listdir(SRC)):
    if f.endswith(".txt"):
        res[f[:-4]] = mask(open(os.path.join(SRC, f), encoding="utf-8").read().rstrip("\n"))
for f in ("dev-1mb.txt",):
    # keep only the error block of the dev log
    t = open(os.path.join(SRC, f), encoding="utf-8").read()
    t = re.sub(r"\x1b\[[0-9;]*m", "", t)
    i = t.index("⨯ Error: Body exceeded")
    res["dev-1mb"] = "\n".join(t[i:].split("\n")[:4])
    m = re.search(r"POST /admin \d+[^\n]*", t)
    res["dev-1mb-post"] = m.group(0) if m else ""
# the overlay's text dump of /menu without remotePatterns: keep the error message only
t = open(os.path.join(SRC, "shots", "s116-err-host.txt"), encoding="utf-8").read()
res["s116-err-host"] = re.search(r"Invalid src prop[^\n<]*next\.config\.js`", t).group(0)
# the signed token's payload (no signature): url, scope, iat, exp
tok = re.search(r"token=([^&\s]+)", open(os.path.join(SRC, "signed-url.txt")).read()).group(1)
import base64
body = tok.split(".")[1]
res["token-payload"] = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
# when each signed-URL check ran (file times of the capture run), as seconds after the token's iat
iat = res["token-payload"]["iat"]
res["signed-times"] = {k: round(os.path.getmtime(os.path.join(SRC, k + ".txt")) - iat) for k in ("signed-200", "signed-expired", "signed-reload")}
json.dump(res, open(os.path.join(OUT, "res.json"), "w"), ensure_ascii=False, indent=1)

for f in sorted(os.listdir(os.path.join(SRC, "shots"))):
    if not f.endswith(".png"):
        continue
    im = Image.open(os.path.join(SRC, "shots", f))
    if im.size[1] > 3000:
        # the long /menu pages: keep the last card only (the new menu)
        h = im.size[1]
        im = im.crop((0, h - 1100, im.size[0], h - 60))
        f = f.replace(".png", "-card.png")
    im.save(os.path.join(OUT, "shots", f), optimize=True)
print(len(res), "outputs,", len(os.listdir(os.path.join(OUT, "shots"))), "shots")

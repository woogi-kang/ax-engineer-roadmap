"""Packs what tools/capture.sh gathered into tools/out/res.json and copies the pictures the deck uses into tools/out/shots.
The private key is cut to its first characters (-----BEGIN PRIVATE KEY-----\\nMIIE…), the clone's path becomes ~/next-cafe,
and the offset ports of this machine (3118, 8180, 9199, 4100) become the lesson's defaults (3000, 8080, 9099, 4000).
Usage: python3 tools/collect.py CAP PROJ   (CAP = capture folder, PROJ = next-cafe clone with tags f117, f118)
"""
import json, os, re, shutil, subprocess, sys

CAP, PROJ = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)
PORTS = {"3118": "3000", "8180": "8080", "9199": "9099", "4100": "4000"}


def rd(*p):
    return open(os.path.join(CAP, *p), encoding="utf-8").read()


def mask(s):
    s = re.sub(r"(MIIE)[A-Za-z0-9+/=\\]+(?:\\n[A-Za-z0-9+/=]+)*", r"\1…", s)
    s = s.replace(PROJ, "~/next-cafe")
    for a, b in PORTS.items():
        s = re.sub(r"(?<=[:])" + a + r"\b", b, s)
    s = re.sub(r"http://192\.0\.2\.2", "http://192.168.0.10", s)
    return s


def git(tag, f):
    return subprocess.run(["git", "-C", PROJ, "show", f"{tag}:{f}"], capture_output=True, text=True, check=True).stdout


def clean_log(s):
    s = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)
    return [l.rstrip() for l in s.split("\n") if l.strip()]


FILES = {
    "f117": ["data/menus.ts", "firestore.rules", ".env.example", "lib/firebase/client.ts", "firebase.json", "components/Reviews.tsx",
             "app/admin/actions.ts", "app/admin/page.tsx"],
    "f118": ["data/menus.ts", "lib/firebase/admin.ts", "scripts/seed-menus.mjs", "firestore.rules", ".env.example",
             "app/admin/actions.ts", "app/admin/page.tsx", "package.json", "firebase.json"],
}
res = {"files": {t: {f: git(t, f) for f in fs} for t, fs in FILES.items()}}
res["variants"] = {}
for v in sorted(os.listdir(os.path.join(HERE, "variants"))):
    root = os.path.join(HERE, "variants", v)
    for dp, _, fns in os.walk(root):
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), root)
            res["variants"].setdefault(v, {})[rel] = open(os.path.join(dp, fn)).read()
res["scripts"] = {f: open(os.path.join(HERE, f)).read() for f in ("race.mjs", "try-delete.mjs")}

T = {fn: mask(rd("t", fn)) for fn in sorted(os.listdir(os.path.join(CAP, "t")))}
res["t"] = {k: v for k, v in T.items() if not k.endswith(".log")}
res["logs"] = {k[:-4]: clean_log(v) for k, v in T.items() if k.endswith(".log")}
res["env_local"] = mask(open(os.path.join(PROJ, ".env.local")).read())
res["texts"] = json.loads(mask(rd("texts.json")))
res["versions"] = json.loads(res["files"]["f118"]["package.json"])["dependencies"]
json.dump(res, open(os.path.join(OUT, "res.json"), "w"), ensure_ascii=False, indent=1)

USED = ["why-admin", "menu", "admin-before", "admin-add", "admin-toggle", "admin-del", "emu-menus", "emu-add", "emu-toggle",
        "tryw-read", "tryw-write", "err-noreplace"]
for n in USED:
    shutil.copy(os.path.join(CAP, "shots", n + ".png"), os.path.join(OUT, "shots", n + ".png"))
print("res.json:", len(json.dumps(res)), "bytes; shots:", len(USED))

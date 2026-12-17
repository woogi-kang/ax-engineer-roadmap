"""Packs what tools/capture.sh gathered into tools/out/res.json and copies the pictures the deck uses into tools/out/shots.
The dev port 3117 is written back as 3000 (the lesson's port). From the emulator log it drops the lines this shared
machine adds and a student's computer does not print: the CLI notice that could not be fetched through the proxy, the
IPv6 (::1) port warnings, and the "multiple instances" warning caused by other emulators running for the same demo id.
Usage: python3 tools/collect.py CAP PROJ   (CAP = capture folder, PROJ = next-cafe clone with tags f112, f117)
"""
import json, os, re, shutil, subprocess, sys

CAP, PROJ = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)


def rd(*p):
    return open(os.path.join(CAP, *p), encoding="utf-8").read()


def clean(s):
    s = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)
    s = s.replace(":3117", ":3000")
    s = re.sub(r"(-----BEGIN PRIVATE KEY-----\\n)[^\"]+", r"\1MIIE…", s)
    return s


def git(tag, f):
    return subprocess.run(["git", "-C", PROJ, "show", f"{tag}:{f}"], capture_output=True, text=True, check=True).stdout


DROP = ("Network:", "Unable to fetch the CLI MOTD", "::1", "consider switching to a different port", "multiple instances of the emulator suite")


def emu_lines(s):
    return [l.rstrip() for l in clean(s).split("\n") if l.strip() and not any(d in l for d in DROP)]


FILES = {
    "f112": ["app/about/page.tsx", "data/orders.json", ".env.example"],
    "f117": ["package.json", ".env.example", ".gitignore", "firebase.json", "firestore.rules", "lib/firebase/client.ts",
             "components/Reviews.tsx", "app/about/page.tsx", "scripts/hello-firestore.mjs"],
}
res = {"files": {t: {f: git(t, f) for f in fs} for t, fs in FILES.items()}}
res["variants"] = {}
for v in sorted(os.listdir(os.path.join(HERE, "variants"))):
    root = os.path.join(HERE, "variants", v)
    for dp, _, fns in os.walk(root):
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), root)
            res["variants"].setdefault(v, {})[rel] = open(os.path.join(dp, fn)).read()

res["t"] = {fn[:-4]: "\n".join(l for l in clean(rd("t", fn)).split("\n") if "MOTD" not in l) for fn in sorted(os.listdir(os.path.join(CAP, "t"))) if fn.endswith(".txt")}
res["emu"] = {fn[4:-4]: emu_lines(rd("t", fn)) for fn in sorted(os.listdir(os.path.join(CAP, "t"))) if fn.startswith("emu-") and fn.endswith(".log")}
res["logs"] = {fn[:-4]: emu_lines(rd("t", fn)) for fn in sorted(os.listdir(os.path.join(CAP, "t"))) if fn.startswith("dev-")}
res["rest_reviews"] = json.loads(rd("t", "rest-reviews.json"))
texts = json.load(open(os.path.join(CAP, "texts.json")))
res["texts"] = {k: (clean(json.dumps(v, ensure_ascii=False)) and json.loads(clean(json.dumps(v, ensure_ascii=False)))) for k, v in texts.items()}
# only the NEXT_PUBLIC_FIREBASE_ lines of the clone's .env.local (demo values); the server lines of 118 stay out
res["env_local_public"] = [l for l in open(os.path.join(PROJ, ".env.local")).read().split("\n") if l.startswith("NEXT_PUBLIC_FIREBASE_")]
json.dump(res, open(os.path.join(OUT, "res.json"), "w"), ensure_ascii=False, indent=1)

USED = ["why-orders", "why-about", "about-before", "about-added", "about-101", "about-expired", "about-noemu", "ui-home", "ui-reviews"]
for n in USED:
    shutil.copy(os.path.join(CAP, "shots", n + ".png"), os.path.join(OUT, "shots", n + ".png"))
print("res.json:", len(json.dumps(res)), "bytes; shots:", len(USED))

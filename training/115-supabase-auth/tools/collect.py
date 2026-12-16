"""Packs what tools/capture.sh gathered into tools/out/res.json and copies the pictures the deck uses into tools/out/shots.
Keys are cut to their first characters (sb_publishable_ACJW…), and the session cookie keeps only the claims it holds.
Usage: python3 tools/collect.py CAP PROJ   (CAP = capture folder, PROJ = next-cafe clone with tags s114, s115)
"""
import base64, json, os, re, shutil, subprocess, sys

CAP, PROJ = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)


def rd(*p):
    return open(os.path.join(CAP, *p), encoding="utf-8").read()


def mask(s):
    s = re.sub(r"(sb_publishable_\w{4})\w+", r"\1…", s)
    s = re.sub(r"(sb_secret_\w{4})[\w-]+", r"\1…", s)
    s = re.sub(r"(postgresql://postgres:)[^@]+@", r"\1****@", s)
    return s


def git(tag, f):
    return subprocess.run(["git", "-C", PROJ, "show", f"{tag}:{f}"], capture_output=True, text=True, check=True).stdout


def clean_log(s):
    s = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)
    return [l.rstrip() for l in s.split("\n") if l.strip()]


FILES = {
    "s114": ["data/orders.ts", "app/cart/actions.ts", "components/OrderForm.tsx", ".env.example", "lib/db.ts"],
    "s115": ["data/orders.ts", "app/cart/actions.ts", ".env.example", "lib/supabase/server.ts", "lib/supabase/proxy.ts",
             "proxy.ts", "app/login/actions.ts", "app/login/page.tsx", "components/LoginForm.tsx", "components/UserMenu.tsx",
             "app/my-orders/page.tsx", "db/orders.sql", "app/layout.tsx", "package.json"],
}
res = {"files": {t: {f: git(t, f) for f in fs} for t, fs in FILES.items()}}
res["variants"] = {}
for v in sorted(os.listdir(os.path.join(HERE, "variants"))):
    root = os.path.join(HERE, "variants", v)
    for dp, _, fns in os.walk(root):
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), root)
            res["variants"].setdefault(v, {})[rel] = open(os.path.join(dp, fn)).read()

T = {}
for fn in sorted(os.listdir(os.path.join(CAP, "t"))):
    T[fn] = mask(rd("t", fn))
res["t"] = {k: v for k, v in T.items() if not k.endswith(".log")}
res["logs"] = {k[:-4]: clean_log(v) for k, v in T.items() if k.endswith(".log")}

texts = json.load(open(os.path.join(CAP, "texts.json")))
ck = texts.pop("cookies_a")
main = next(c for c in ck if c["name"].endswith("-auth-token"))
sess = json.loads(base64.urlsafe_b64decode(main["value"][7:] + "=="))
claims = json.loads(base64.urlsafe_b64decode(sess["access_token"].split(".")[1] + "=="))
hdr = json.loads(base64.urlsafe_b64decode(sess["access_token"].split(".")[0] + "=="))
res["cookies"] = [{k: c[k] for k in ("name", "httpOnly", "sameSite", "len")} for c in ck]
res["session_keys"] = list(sess.keys())
res["claims"] = claims
res["jwt_alg"] = hdr.get("alg")
res["texts"] = texts
res["versions"] = json.loads(res["files"]["s115"]["package.json"])["dependencies"]
json.dump(res, open(os.path.join(OUT, "res.json"), "w"), ensure_ascii=False, indent=1)

USED = ["why-cart-before", "why-orders", "login-page", "signup-a", "cart-anon", "cart-a", "my-a", "my-b", "orders-all",
        "after-logout", "err-wrongpw", "err-exists", "err-short", "forge-getsession", "forge-getclaims", "noconn",
        "formuid-a", "formuid-b", "confirm-signup", "confirm-early", "confirm-mail", "confirm-after"]
for n in USED:
    shutil.copy(os.path.join(CAP, "shots", n + ".png"), os.path.join(OUT, "shots", n + ".png"))
print("res.json:", len(json.dumps(res)), "bytes; shots:", len(USED))

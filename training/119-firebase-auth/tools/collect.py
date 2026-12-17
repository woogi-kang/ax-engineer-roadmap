"""Packs what tools/capture.sh gathered into tools/out/res.json and copies the pictures the deck uses into tools/out/shots.
The capture ran on offset ports (3119, 8280, 9299, 4200 ...) so it could live beside other lessons.
Everything is rewritten back to the ports students see (3000, 8080, 9099, 4000 ...).
The private key is masked, and the session cookie keeps only the claims it holds (never the cookie itself).
Usage: python3 tools/collect.py CAP PROJ   (CAP = capture folder, PROJ = next-cafe clone with tags f118, f119)
"""
import base64, json, os, re, shutil, subprocess, sys

CAP, PROJ = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)

PORTS = {"3119": "3000", "8280": "8080", "9170": "9150", "9299": "9099", "4200": "4000", "4420": "4400", "4520": "4500"}


def ports(s):
    for a, b in PORTS.items():
        s = re.sub(rf"(?<!\d){a}(?!\d)", b, s)
    return s


def mask(s):
    s = re.sub(r"-----BEGIN PRIVATE KEY-----[^\"\n]*", r"-----BEGIN PRIVATE KEY-----\\nMIIE…", s)
    s = re.sub(r"eyJ[\w-]+\.eyJ[\w-]+\.[\w-]*", "eyJ…", s)
    return ports(s)


def git(tag, f):
    return subprocess.run(["git", "-C", PROJ, "show", f"{tag}:{f}"], capture_output=True, text=True, check=True).stdout


def clean_log(s):
    s = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)
    return [l.rstrip() for l in s.split("\n") if l.strip()]


def claims_of(tok):
    p = tok.split(".")
    return json.loads(base64.urlsafe_b64decode(p[0] + "==")), json.loads(base64.urlsafe_b64decode(p[1] + "=="))


FILES = {
    "f118": ["app/cart/actions.ts", "components/OrderForm.tsx", "data/orders.ts", "firestore.rules", "app/layout.tsx"],
    "f119": ["lib/firebase/client.ts", "lib/firebase/admin.ts", "app/api/session/route.ts", "lib/auth.ts", "proxy.ts",
             "components/LoginForm.tsx", "components/AuthNav.tsx", "components/MyOrders.tsx", "components/OrderForm.tsx",
             "app/cart/actions.ts", "data/orders.ts", "firestore.rules", ".env.example", "firebase.json", "package.json",
             "app/api/orders/route.ts", "app/my-orders/page.tsx", "app/login/page.tsx", "app/layout.tsx"],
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
    T[fn] = mask(open(os.path.join(CAP, "t", fn), encoding="utf-8").read())
acc = json.loads(T["accounts.json"])
T["accounts.json"] = json.dumps({"users": [{k: u[k] for k in ("localId", "email")} for u in acc["userInfo"]]}, ensure_ascii=False)
res["t"] = {k: v for k, v in T.items() if not k.endswith(".log")}
res["logs"] = {k[:-4]: clean_log(v) for k, v in T.items() if k.endswith(".log")}

texts = json.load(open(os.path.join(CAP, "texts.json")))
hdr, claims = claims_of(texts.pop("session_a"))
texts.pop("session_fresh", None)
res["claims"] = claims
res["jwt_alg"] = hdr.get("alg")
res["texts"] = json.loads(mask(json.dumps(texts, ensure_ascii=False)))
res["versions"] = json.loads(res["files"]["f119"]["package.json"])["dependencies"]
json.dump(res, open(os.path.join(OUT, "res.json"), "w"), ensure_ascii=False, indent=1)

USED = ["why-cart-before", "why-orders", "login-page", "signup-a", "cart-anon", "cart-a", "my-a", "my-b", "emu-auth",
        "emu-orders", "err-wrongpw", "err-nouser", "err-exists", "err-weak", "raw-wrongpw", "raw-weak", "nowhere",
        "formuid-a", "formuid-b", "desync", "after-logout", "revoked"]
for n in USED:
    shutil.copy(os.path.join(CAP, "shots", n + ".png"), os.path.join(OUT, "shots", n + ".png"))
print("res.json:", len(json.dumps(res)), "bytes; shots:", len(USED))

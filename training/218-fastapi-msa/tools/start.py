"""Makes start/ (what students unzip over ~/shop-msa) from the end code s218, the stages in tools/out/res.json and the scripts of this folder.
Usage: python3 tools/start.py          writes start/
       from start import files          {path: text} for verify.py"""
import json, os, shutil
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END = os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps", "s218")
DONE = ["main.py", "models.py", "db.py", "worker.py", "settings.py", "conftest.py", "test_board.py", "pyproject.toml", ".env.example"]


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def files():
    code = json.loads(read(CH, "tools", "out", "res.json"))["code"]
    o = {f: read(END, f) for f in ("pyproject.toml", "nginx.conf", ".gitignore", "uv.lock")}
    o |= {"apps/photo-api/" + f: read(END, "apps", "photo-api", f) for f in sorted(os.listdir(os.path.join(END, "apps", "photo-api"))) if os.path.isfile(os.path.join(END, "apps", "photo-api", f))}
    o |= {"apps/shop-api/" + f: read(CH, f) for f in ("measure.py", "knock.py", "more_products.sql", "clean_up.sql")}
    o |= {f"boards/{k}.py": code["v/" + k] for k in ("join", "each", "once")} | {"boards/safe.py": read(END, "apps", "shop-api", "board.py")}
    return o | {"done/" + f: read(END, "apps", "shop-api", f) for f in DONE}


if __name__ == "__main__":
    shutil.rmtree(os.path.join(CH, "start"), ignore_errors=True)
    for k, t in files().items():
        p = os.path.join(CH, "start", k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)

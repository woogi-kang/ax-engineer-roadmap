import sys

import httpx2

form = {"username": sys.argv[1], "password": "shop-pass-1"}
res = httpx2.post("http://localhost:8000/token", data=form)
res.raise_for_status()
print(res.json()["access_token"])

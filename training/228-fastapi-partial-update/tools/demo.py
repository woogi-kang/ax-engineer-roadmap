"""Runs every command of FastAPI 28강 against real servers and saves what they printed to tools/out/*.txt.
How to set up the containers: ../../tools/formatlab.py. Takes about a minute."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from formatlab import Lab  # noqa: E402

lab = Lab(__file__)
BOSS = '-H "Authorization: Bearer $BOSS"'
ME = '-H "Authorization: Bearer $TOKEN"'
PEN = "curl localhost:8000/products/2"


def patch(body):
    return f"curl -i -X PATCH localhost:8000/products/2 {BOSS} --json '{body}'"


NONE_MODEL = ("models.py", ("from pydantic import MISSING, BaseModel, Field", "from pydantic import BaseModel, Field"),
              ("""    name: str | MISSING = MISSING
    price: int | MISSING = Field(default=MISSING, gt=0)
    soldOut: bool | MISSING = MISSING
    memo: str | None | MISSING = MISSING
""", """    name: str | None = None
    price: int | None = Field(default=None, gt=0)
    soldOut: bool | None = None
    memo: str | None = None
"""))
DUMP = "body.model_dump(exclude_unset=True)"
start, project = lab.make("start"), lab.make("project")
plain = lab.make("project", NONE_MODEL, ("products.py", (DUMP, "body.model_dump()")))
unset = lab.make("project", NONE_MODEL)
no_none = lab.make("project", NONE_MODEL, ("products.py", (DUMP, "body.model_dump(exclude_none=True)")))
CHECK = """    try:
        ProductIn.model_validate(sale.model_dump(exclude={"id"}))
    except ValidationError:
        raise HTTPException(status_code=400, detail="할인한 가격은 0원보다 커야 해요")
"""
unchecked = lab.make("project", ("products.py", (CHECK, "")), ("alerts.py", ("BASE.model_copy(deep=True)", "BASE.model_copy()")))

lab.seed(start)
lab.sh(start, "uv run seed.py", "seed")
lab.sh(start, "uv run pytest", "test_start")
lab.sh(project, "uv run pytest", "test_project")
for name in ("try_dump", "try_copy", "try_nested"):
    lab.sh(project, f"uv run {name}.py", name)
SETUP = "from copy import copy, deepcopy; data = [{'id': n, 'kinds': ['주문 접수']} for n in range(1000)]"
for kind in ("copy", "deepcopy"):
    lab.sh(project, f'uv run python -m timeit -s "{SETUP}" "{kind}(data)"', "time_" + kind)
lab.sh(project, """uv run python -c "from models import ProductPatch; print(ProductPatch.model_validate_json('{\\"price\\": 5300}').model_fields_set)\"""", "fields_set")

with lab.server(start) as s:
    t = s.tokens()
    lab.sh(start, PEN, "pen_before")
    lab.sh(start, f"""curl -i -X PATCH localhost:8000/products/2 {BOSS} --json '{{"price": 5300}}'""", "patch_405", **t)
    lab.sh(start, f"""curl -X PUT localhost:8000/products/2 {BOSS} --json '{{"name": "볼펜", "price": 5300}}'""", "put_price", **t)
    lab.sh(start, f"""curl -i localhost:8000/orders {ME} --json '{{"productId": 2}}'""", "order_pen", **t)
with lab.server(plain) as s:
    t = s.tokens()
    lab.sh(plain, patch('{"price": 5300}'), "plain_500", **t)
    lab.save("plain_log", "\n".join(s.lines("NotNullViolation: ")))
    lab.sh(plain, PEN, "plain_pen")
with lab.server(unset) as s:
    t = s.tokens()
    lab.sql_log(True)
    lab.sh(unset, patch('{"price": 5300}'), "unset_200", **t)
    lab.save("sql_price", "\n".join(lab.sql_lines("UPDATE products SET")))
    lab.sql_log(False)
    lab.sh(unset, patch('{"price": null}'), "unset_null", **t)
    lab.save("unset_log", "\n".join(s.lines("NotNullViolation: ")))
with lab.server(no_none) as s:
    lab.sh(no_none, patch('{"memo": null, "soldOut": false}'), "none_memo", **s.tokens())
with lab.server(project) as s:
    t = s.tokens()
    lab.sh(project, patch('{"price": 5300}'), "ok_price", **t)
    lab.sh(project, patch('{"price": null}'), "ok_null", **t)
    lab.sh(project, patch('{"memo": null, "soldOut": false}'), "ok_memo", **t)
    lab.sh(project, patch("{}"), "ok_empty", **t)
    lab.sh(project, f'curl "localhost:8000/products/1/sale?off=500" {BOSS}', "sale_ok", **t)
    lab.sh(project, f'curl -i "localhost:8000/products/1/sale?off=5000" {BOSS}', "sale_400", **t)
    lab.sh(project, 'curl "localhost:8000/alerts?sale=true"', "alerts_deep_1")
    lab.sh(project, "curl localhost:8000/alerts", "alerts_deep_2")
with lab.server(unchecked) as s:
    lab.sh(unchecked, f'curl -i "localhost:8000/products/1/sale?off=5000" {BOSS}', "sale_minus", **s.tokens())
    lab.sh(unchecked, "curl localhost:8000/alerts", "alerts_0")
    lab.sh(unchecked, 'curl "localhost:8000/alerts?sale=true"', "alerts_1")
    lab.sh(unchecked, "curl localhost:8000/alerts", "alerts_2")
lab.versions()
lab.close()

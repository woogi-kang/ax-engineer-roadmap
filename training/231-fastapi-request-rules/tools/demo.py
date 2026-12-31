"""Runs every command of FastAPI 31강 against real servers and saves what they printed to tools/out/*.txt.
How to set up the containers: ../../tools/formatlab.py. Takes about a minute."""

import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from formatlab import Lab  # noqa: E402

lab = Lab(__file__)
BOSS, ME = '-H "Authorization: Bearer $BOSS"', '-H "Authorization: Bearer $TOKEN"'
COUNT = """uv run python -c "import json, sys; print(len(json.load(sys.stdin)['items']), '건')\""""
STREAM = f"curl -N -m 2 localhost:8000/packing/orders {BOSS} 2>/dev/null | head -2"

start, project = lab.make("start"), lab.make("project")
no_alias = lab.make("project", ("packing.py", ("            body = Order.model_validate(order).model_dump(by_alias=True)\n", "            body = Order.model_validate(order).model_dump()\n")))
heir = lab.make("project", ("models.py", ("class Coupon(CouponFields):", "class Coupon(CouponIn):")))


def coupon(code="new2027", amount=1000, start_="2027-01-01T00:00:00+09:00", end="2027-01-08T00:00:00+09:00"):
    return f"""curl -i localhost:8000/coupons {BOSS} --json '{{"code": "{code}", "amount": {amount}, "startsAt": "{start_}", "endsAt": "{end}"}}'"""


lab.seed(start)
lab.sh(start, "uv run pytest", "test_start")
lab.sh(project, "uv run pytest", "test_project")
for name in ("try_money", "try_webhook"):
    lab.sh(project, f"uv run {name}.py", name)
lab.sh(start, """grep -n 'Depends(get_conn, scope="function")' *.py | wc -l""", "count_conn")
lab.sh(project, """uv run python -c "from datetime import datetime, timezone; print(datetime(2027, 1, 1) < datetime.now(timezone.utc))" 2>&1 | tail -1""", "naive_compare")

with lab.server(start) as s:
    t = s.tokens()
    lab.sh(start, f"""curl localhost:8000/orders {ME} --json '{{"productId": 1, "Qty": 5}}'""", "old_qty", **t)
    lab.sh(start, f'curl "localhost:8000/orders?Limit=5" {ME} | {COUNT}', "old_limit", **t)
    lab.sh(start, f"""curl localhost:8000/products {BOSS} --json '{{"name": "   ", "price": 5200}}'""", "old_blank", **t)
with lab.server(project) as s:
    t = s.tokens()
    lab.sh(project, f"""curl -i localhost:8000/orders {ME} --json '{{"productId": 1, "Qty": 5}}'""", "new_qty", **t)
    lab.sh(project, f'curl -i "localhost:8000/orders?Limit=5" {ME}', "new_limit", **t)
    lab.sh(project, f'curl "localhost:8000/orders?limit=5" {ME} | {COUNT}', "new_limit_ok", **t)
    lab.sh(project, f"""curl -i localhost:8000/products {BOSS} --json '{{"name": "   ", "price": 5200}}'""", "new_blank", **t)
    lab.sh(project, f"""curl localhost:8000/products {BOSS} --json '{{"name": " 지우개 ", "price": 1300}}'""", "new_strip", **t)
    lab.sh(project, coupon(" new2027 "), "coupon_201", **t)
    lab.sh(project, coupon("NEW2027"), "coupon_409", **t)
    lab.sh(project, coupon("spring", end="2026-12-01T00:00:00+09:00"), "coupon_period", **t)
    lab.sh(project, coupon("spring", start_="2027-01-01T00:00:00"), "coupon_naive", **t)
    lab.sh(project, coupon("새해!", 0), "coupon_two", **t)
    lab.sh(project, "curl localhost:8000/products/2", "camel_product")
    lab.sh(project, f'curl "localhost:8000/orders?limit=1" {ME}', "camel_order", **t)
    lab.sh(project, f"""curl -X PATCH localhost:8000/orders/3 {BOSS} --json '{{"status": "완료"}}'""", **t)
    lab.sh(project, f'curl -G localhost:8000/orders {ME} -d "limit=5" --data-urlencode "status=완료"', "status_done", **t)
    lab.sh(project, STREAM, "stream_ok", **t)
    lab.sh(project, "curl localhost:8000/openapi.json | uv run python -c \"import json, sys; print(list(json.load(sys.stdin)['components']['schemas']['CouponIn']['properties']))\"", "docs_coupon")
with lab.server(no_alias) as s:
    lab.sh(no_alias, STREAM, "stream_snake", **s.tokens())
with lab.server(heir) as s:
    old = "INSERT INTO coupons (code, amount, starts_at, ends_at) VALUES ('봄맞이 할인', 500, '2026-03-01 00:00+09', '2026-03-08 00:00+09')"
    subprocess.run(["docker", "exec", lab.box, "psql", "-U", "postgres", "-d", "format_demo", "-c", old], check=True, capture_output=True)
    lab.sh(heir, f"curl -i localhost:8000/coupons/1 {BOSS}", "heir_500", **s.tokens())
    lab.save("heir_log", "\n".join(s.lines("ResponseValidationError")))
with lab.server(project, seed=False) as s:
    lab.sh(project, f"curl -i localhost:8000/coupons/1 {BOSS}", "heir_200", **s.tokens())
lab.versions()
lab.close()

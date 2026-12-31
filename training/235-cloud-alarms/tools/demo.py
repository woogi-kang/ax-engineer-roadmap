"""README의 실습을 start에서 차례로 실행하고, 화면에 넣은 출력을 tools/out/에 저장해요.

Usage: python3 tools/demo.py            (전부, 50분쯤)
       python3 tools/demo.py slow aws  (고른 단계만. 앞 단계가 남긴 /tmp/l235-demo를 이어서 써요)

다른 실습과 겹치지 않게 18300, 19390, 19393 포트를 쓰고, 저장할 때는 README의 포트로 바꿔 적어요.
시간은 세 번 재고 가운데 값을 써요. 세 번의 값은 out/res.json에 있어요.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CH, OUT, LAB = os.path.dirname(HERE), os.path.join(HERE, "out"), "/tmp/l235-demo"
PORTS = {"localhost:8000": "localhost:18300", "localhost:9090": "localhost:19390"}
ENV = dict(os.environ, COMPOSE_PROJECT_NAME="l235-alarm", COMPOSE_PROGRESS="quiet", LANG="C.UTF-8", NO_PROXY="localhost,127.0.0.1")
AWS = ("docker run --rm --network host -v /tmp/l235-demo:/aws -e AWS_ACCESS_KEY_ID=test -e AWS_SECRET_ACCESS_KEY=test "
       "-e AWS_DEFAULT_REGION=ap-northeast-2 -e AWS_ENDPOINT_URL=http://localhost:19355 -e NO_PROXY=localhost amazon/aws-cli")
OVERRIDE = """services:
  app:
    ports: !override ["127.0.0.1:18300:8000"]
  prometheus:
    ports: !override ["127.0.0.1:19390:9090"]
  alertmanager:
    ports: !override ["127.0.0.1:19393:9093"]
"""
RES_FILE = os.path.join(OUT, "res.json")
RES = json.load(open(RES_FILE)) if os.path.exists(RES_FILE) else {}


def sh(cmd):
    if "compose exec" not in cmd:  # inside a container the ports stay
        for a, b in PORTS.items():
            cmd = cmd.replace(a, b)
    r = subprocess.run(["bash", "-c", cmd], cwd=LAB, env=ENV, capture_output=True, text=True)
    text = r.stdout + "".join(l + "\n" for l in r.stderr.splitlines() if "UV_NATIVE_TLS" not in l and "obsolete" not in l)
    for a, b in PORTS.items():
        text = text.replace(b, a)
    return text.replace("l235-alarm", "shop-alarm")


def rec(name, *cmds, show=None):
    """Runs the commands and saves "$ command" and its output."""
    out = ""
    for k, c in enumerate(cmds):
        out += f"$ {show[k] if show else c}\n{sh(c).rstrip()}\n"
    save(name, out)


def save(name, text):
    text = re.sub(r"\n{3,}", "\n\n", text).rstrip() + "\n"
    with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"--- {name}\n{text}", flush=True)


def note(**kw):
    RES.update(kw)
    with open(RES_FILE, "w", encoding="utf-8") as f:
        json.dump(RES, f, ensure_ascii=False, indent=1)


def clock():
    return time.strftime("%H:%M:%S", time.gmtime(time.time() + 9 * 3600))


def inbox(t0=0.0):
    """Lines the inbox wrote after t0, as (time, text)."""
    rows = []
    for l in sh("docker compose logs inbox --no-log-prefix -t").splitlines():
        stamp, _, text = l.partition(" ")
        m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\.(\d+)Z", stamp)
        if m:
            t = time.mktime(time.strptime(m[1], "%Y-%m-%dT%H:%M:%S")) - time.timezone + float("0." + m[2])
            if t >= t0:
                rows.append((t, text))
    return rows


def wait_inbox(words, t0, limit):
    """Waits until the inbox writes a line that holds every word. Returns its time, or None."""
    while time.time() - t0 < limit:
        for t, text in inbox(t0):
            if all(w in text for w in words):
                return t
        time.sleep(1)
    return None


def order():
    return sh("curl -s -o /dev/null -w '%{http_code}' localhost:8000/orders --json '{\"product_id\": 1}'").strip()


def wait_order():
    while order() != "201":
        time.sleep(0.5)
    return time.time()


def rules(text):
    with open(os.path.join(LAB, "monitoring", "alerts.yml"), "w", encoding="utf-8") as f:
        f.write(text)
    print(sh("docker compose restart prometheus"))
    time.sleep(3)


def query(q):
    return json.loads(sh(f"curl -s localhost:9090/api/v1/query --data-urlencode 'query={q}'"))["data"]["result"]


def put(*names):
    for n in names:
        shutil.copy(os.path.join(CH, "project", n), os.path.join(LAB, n))


V1 = """groups:
  - name: shop
    rules:
      - alert: OrdersFailing
        expr: |
          sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m]))
            / sum(rate(shop_requests_total{path="/orders"}[1m])) > 0.05
        annotations:
          summary: 주문의 {{ $value | humanizePercentage }}가 실패하고 있어요
"""
V2 = V1.replace("        annotations:", "        for: 30s\n        annotations:")
V3 = V2.replace("> 0.05\n", "> 0.05\n          and sum(increase(shop_requests_total{path=\"/orders\"}[1m])) >= 20\n")


def step_start():
    """1. The shop without metrics: what three addresses say in three states."""
    if os.path.isdir(LAB):
        sh("docker compose down -v")
        shutil.rmtree("/tmp/l235-demo")
    shutil.copytree(os.path.join(CH, "start"), LAB)
    with open(os.path.join(LAB, "compose.override.yaml"), "w") as f:
        f.write(OVERRIDE)
    sh("sed -i s/:8000/:18300/ check.sh")
    print(sh("docker compose up -d --build"))
    time.sleep(8)
    rec("check_ok", "bash check.sh")
    sh("docker compose stop db")
    rec("check_db", "bash check.sh")
    sh("docker compose start db")
    wait_order()
    rec("rename", 'docker compose exec db psql -U postgres -d shop_demo -c "ALTER TABLE orders RENAME COLUMN qty TO quantity"')
    rec("check_rename", "bash check.sh")
    sh('docker compose exec db psql -U postgres -d shop_demo -c "ALTER TABLE orders RENAME COLUMN quantity TO qty"')
    rec("check_back", "bash check.sh")


def step_metrics():
    """2. Metrics."""
    out = sh("uv add prometheus-client")
    save("uv_add", "$ uv add prometheus-client\n" + "\n".join(l for l in out.splitlines() if l.startswith(("Resolved", " + prometheus"))))
    put("metrics.py", "main.py")
    print(sh("docker compose up -d --build"))
    time.sleep(70)
    raw = sh("docker compose exec prometheus wget -qO- http://app:9100/metrics")
    keep = [l for l in raw.splitlines() if re.match(r"shop_requests_total|shop_request_seconds_(bucket\{le=\"(0.01|0.05|1.0|\+Inf)\",path=\"/orders|count\{path=\"/orders)|shop_db", l)]
    save("raw", "$ docker compose exec prometheus wget -qO- http://app:9100/metrics\n" + "\n".join(keep))
    q = "docker compose exec prometheus promtool query instant http://localhost:9090 "
    rec("q_ratio", q + """'sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m])) / sum(rate(shop_requests_total{path="/orders"}[1m]))'""")
    rec("q_p95", q + """'histogram_quantile(0.95, sum by (path, le) (rate(shop_request_seconds_bucket[1m])))'""")


def quiet():
    """Waits until the 1 minute window holds no failure and no alarm is on."""
    while [r for r in query('sum(increase(shop_requests_total{result="5xx"}[1m])) > 0')] or query('ALERTS{alertname!="Heartbeat"}'):
        time.sleep(3)
    time.sleep(15)


def step_first():
    """3. The first alarm."""
    rules(V1)
    rec("rules_check", "docker compose exec prometheus promtool check rules /etc/prometheus/alerts.yml")
    quiet()
    t0, c0 = time.time(), clock()
    sh("docker compose stop db")
    t = wait_inbox(["울림", "OrdersFailing"], t0, 120)
    note(first_alarm=round(t - t0, 1))
    sh("docker compose start db")
    wait_inbox(["해결", "OrdersFailing"], t0, 180)
    save("first", f"$ date +%T\n{c0}\n$ docker compose stop db\n$ docker compose logs -f inbox --no-log-prefix\n" + "\n".join(x for _, x in inbox(t0)))


def dawn(name, text):
    """Four orders at dawn, one of them fails while the database restarts."""
    rules(text)
    sh("docker compose stop customers")
    quiet()
    time.sleep(60)
    t0 = time.time()
    codes = [order(), order(), order()]
    sh("docker compose stop db")
    codes.append(order())
    sh("docker compose start db")
    top = 0
    while time.time() - t0 < 100:
        r = query('sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m])) / sum(rate(shop_requests_total{path="/orders"}[1m]))')
        v = float(r[0]["value"][1]) if r else 0
        top = max(top, v if v == v else 0)
        time.sleep(3)
    lines = [x for _, x in inbox(t0)]
    save(name, "상태 코드 " + " ".join(codes) + f"\n가장 높은 실패 비율 {top:.2f}\n" + ("\n".join(lines) or "(알람 없음)"))
    note(**{name: {"codes": codes, "top": round(top, 3), "fired": any("울림" in l for l in lines)}})
    sh("docker compose start customers")


def step_dawn():
    dawn("dawn_v1", V1)
    dawn("dawn_v2", V2)
    dawn("dawn_v3", V3)


def step_final():
    """5. Levels, inhibition; 6. metrics that stop, the test alarm, the heartbeat."""
    with open(os.path.join(CH, "project", "monitoring", "alerts.yml"), encoding="utf-8") as f:
        final = f.read()
    put("runbook.md")
    # without inhibit_rules first: how many alarms one stopped database makes
    rules(final[:final.index("      - alert: MetricsMissing")])
    quiet()
    t0 = time.time()
    sh("docker compose stop db")
    wait_inbox(["울림", "OrdersFailing"], t0, 150)
    time.sleep(20)
    many = [x for _, x in inbox(t0) if "[신호]" not in x]
    save("noisy", "\n".join(many))
    # an app that is gone: the failing alarm turns into "resolved"
    sh("docker compose stop app")
    wait_inbox(["해결", "OrdersFailing"], t0, 300)
    time.sleep(45)
    save("fake_resolved", "\n".join(x for _, x in inbox(t0) if "[신호]" not in x))
    sh("docker compose start db app")
    put("monitoring/alertmanager.yml")
    sh("docker compose restart alertmanager")
    rules(final)
    rec("am_check", "docker compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml")
    wait_order()
    quiet()
    t0 = time.time()
    sh("docker compose stop db")
    wait_inbox(["울림", "OrdersFailing"], t0, 150)
    time.sleep(20)
    one = [x for _, x in inbox(t0) if "[신호]" not in x]
    save("inhibited", "\n".join(one))
    note(noisy=sum("울림" in x for x in many), inhibited=sum("울림" in x for x in one))
    sh("docker compose start db")
    wait_order()
    quiet()


def step_missing():
    runs = []
    for k in range(3):
        t0, c0 = time.time(), clock()
        sh("docker compose stop app")
        t = wait_inbox(["울림", "MetricsMissing"], t0, 150)
        runs.append(round(t - t0, 1))
        save("missing", f"$ date +%T\n{c0}\n$ docker compose stop app\n$ docker compose logs -f inbox --no-log-prefix\n" + "\n".join(x for _, x in inbox(t0)))
        sh("docker compose start app")
        wait_order()
        quiet()
    note(missing=runs)


def step_path():
    t0 = time.time()
    rec("test_alarm", """docker compose exec alertmanager amtool alert add TestAlarm severity=page --annotation='summary="시험이에요. 보이면 답해 주세요"' --alertmanager.url=http://localhost:9093""")
    wait_inbox(["울림", "TestAlarm"], t0, 60)
    save("test_alarm_in", "\n".join(x for _, x in inbox(t0)))
    runs = {}
    for name in ("alertmanager", "prometheus"):
        runs[name] = []
        for k in range(3 if name == "alertmanager" else 1):
            t0, c0 = time.time(), clock()
            sh(f"docker compose stop {name}")
            t = wait_inbox(["정기 신호가 없어요"], t0, 500)
            runs[name].append(round(t - t0, 1))
            save(f"beat_{name}", f"$ date +%T\n{c0}\n$ docker compose stop {name}\n$ docker compose logs -f inbox --no-log-prefix\n" + "\n".join(x for _, x in inbox(t0) if "신호" in x))
            sh(f"docker compose start {name}")
            wait_inbox(["정기 신호가 들어와요"], time.time() - 1, 120)
            time.sleep(12)
    note(beat=runs)


def failed():
    r = query('sum(shop_requests_total{path="/orders", result="5xx"})')
    return round(float(r[0]["value"][1]))


def step_drill():
    """7. The first drill, three times: break, alarm, recover, resolved."""
    db = []
    for k in range(3):
        quiet()
        before, t0, c0 = failed(), time.time(), clock()
        sh("docker compose stop db")
        ta = wait_inbox(["울림", "OrdersFailing"], t0, 150)
        ca = clock()
        rec("drill_check", "bash check.sh")
        rec("drill_ps", "docker compose ps -a --format 'table {{.Service}}\\t{{.Status}}'")
        cf = clock()
        sh("docker compose start db")
        t1 = wait_order()
        c1 = clock()
        rec("drill_check_after", "bash check.sh")
        tr = wait_inbox(["해결", "OrdersFailing"], t0, 300)
        time.sleep(6)
        db.append({"alarm": round(ta - t0, 1), "back": round(t1 - t0, 1), "resolved": round(tr - t0, 1), "failed": failed() - before, "clock": [c0, ca, cf, c1]})
        save(f"drill_db{k + 1}", "\n".join(x for _, x in inbox(t0)))
        note(db=db)


def step_slow():
    """7. The second drill: a feature with a slow query, three times."""
    slow = []
    quiet()
    pq = "docker compose exec prometheus promtool query instant http://localhost:9090 "
    rec("base", pq + "'rate(process_cpu_seconds_total{job=\"shop\"}[1m])'", pq + "'max_over_time(shop_db_connections_used[1m])'")
    for k in range(3):
        quiet()
        t0, c0 = time.time(), clock()
        sh("SHOW_SOLD=1 docker compose up -d app")
        ta = wait_inbox(["울림", "PagesSlow"], t0, 200)
        rec("slow_check", "bash check.sh")
        rec("slow_time", "curl -s -o /dev/null -w '%{time_total}\\n' localhost:8000/products")
        rec("slow_used", pq + "'max_over_time(shop_db_connections_used[1m])'")
        rec("slow_cpu", pq + "'rate(process_cpu_seconds_total{job=\"shop\"}[1m])'")
        rec("slow_p95", pq + "'histogram_quantile(0.95, sum by (path, le) (rate(shop_request_seconds_bucket[1m])))'")
        sh("SHOW_SOLD=0 docker compose up -d app")
        t1 = wait_order()
        c1 = clock()
        tr = wait_inbox(["해결", "PagesSlow"], t0, 300)
        slow.append({"alarm": round(ta - t0, 1), "back": round(t1 - t0, 1), "resolved": round(tr - t0, 1), "clock": [c0, c1]})
        save(f"drill_slow{k + 1}", "\n".join(x for _, x in inbox(t0)))
        note(slow=slow)


def step_rules():
    """Rule tests, and the same tests when the least number of requests is taken out."""
    cmd = "docker compose exec -w /etc/prometheus prometheus promtool test rules alerts_test.yml"
    put("monitoring/alerts.yml", "monitoring/alerts_test.yml")
    rec("rules_test", cmd)
    path = os.path.join(LAB, "monitoring", "alerts.yml")
    text = open(path, encoding="utf-8").read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(re.sub(r"          and sum\(increase\(shop_requests_total.*\n", "", text))
    rec("rules_test_bad", cmd)
    put("monitoring/alerts.yml")


def step_shots():
    rec("versions", "docker compose exec app uv run --no-dev python -V", "docker compose exec prometheus prometheus --version", "docker compose exec alertmanager alertmanager --version", "docker compose exec db postgres --version")


def step_aws():
    sh("docker run -d --name l235-moto -p 127.0.0.1:19355:5000 motoserver/moto")
    time.sleep(6)
    topic = sh(AWS + " sns create-topic --name shop-oncall --query TopicArn --output text").strip()

    def one(name, *cmds):
        rec(name, *[AWS + c[3:].replace('"$TOPIC"', topic) for c in cmds], show=cmds)

    one("aws_topic", "aws sns create-topic --name shop-oncall --query TopicArn --output text")
    one("aws_sub", 'aws sns subscribe --topic-arn "$TOPIC" --protocol email --notification-endpoint oncall@example.com --query SubscriptionArn --output text')
    one("aws_put", """aws cloudwatch put-metric-alarm --alarm-name shop-failing --alarm-description 'runbook.md의 "주문이 실패할 때"' --metrics file://cloud/shop-alarm.json --comparison-operator GreaterThanThreshold --threshold 5 --evaluation-periods 3 --datapoints-to-alarm 2 --treat-missing-data notBreaching --alarm-actions "$TOPIC\"""",
        "aws cloudwatch describe-alarms --query 'MetricAlarms[].[AlarmName,StateValue,Threshold]' --output table")
    one("aws_test", 'aws cloudwatch set-alarm-state --alarm-name shop-failing --state-value ALARM --state-reason "알람 경로 시험"',
        "aws cloudwatch describe-alarms --query 'MetricAlarms[].[AlarmName,StateValue,StateReason]' --output table")
    one("aws_version", "aws --version")
    sh("docker rm -f l235-moto")


def step_down():
    print(sh("docker compose down -v"))


STEPS = ["start", "metrics", "first", "dawn", "final", "missing", "path", "drill", "slow", "rules", "shots", "aws", "down"]
os.makedirs(OUT, exist_ok=True)
for s in sys.argv[1:] or STEPS:
    print("=====", s, clock(), flush=True)
    globals()["step_" + s]()

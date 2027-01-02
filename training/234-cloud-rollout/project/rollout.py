"""새 버전으로 보내는 요청을 기준에 맞춰 늘리고, 기준을 넘으면 되돌려요. 사용법: uv run rollout.py v2"""

import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from measure import read_log, summarize

RULES = json.loads(Path("rules.json").read_text(encoding="utf-8"))


def compose(*command):
    subprocess.run(["docker", "compose", *command], check=True, capture_output=True)


def set_split(percent):
    """새 버전으로 보낼 비율을 적고, nginx가 설정을 다시 읽게 해요."""
    line = f"    {percent}%  canary;\n" if percent else ""
    text = "split_clients $request_id $target {\n" + line + "    *    stable;\n}\n"
    Path("door/split.conf").write_text(text, encoding="utf-8", newline="\n")
    compose("exec", "-T", "door", "nginx", "-t")
    compose("exec", "-T", "door", "nginx", "-s", "reload")


def deploy(service, version):
    """.env의 버전을 바꾸고 그 컨테이너만 새로 만들어요. 준비될 때까지 기다려요."""
    env = Path(".env").read_text(encoding="utf-8")
    name = service.upper()
    Path(".env").write_text(re.sub(f"{name}=.*", f"{name}={version}", env), encoding="utf-8", newline="\n")
    compose("up", "-d", "--no-deps", "--wait", service)


def judge(canary, time_is_up):
    """새 버전의 숫자를 보고 "기다리기", "통과"나 멈출 이유를 골라요."""
    too_many = canary["error_rate"] > RULES["max_error_rate"]
    if too_many and canary["errors"] >= RULES["stop_errors"]:
        return "오류율 초과"
    if not time_is_up:
        return "기다리기"
    if canary["count"] < RULES["min_requests"]:
        return "요청 부족"
    if too_many:
        return "오류율 초과"
    if canary["p95_ms"] > RULES["max_p95_ms"]:
        return "p95 초과"
    return "통과"


def watch(percent):
    """한 단계를 지켜보고 (판정, 새 버전의 숫자)를 반환해요."""
    set_split(percent)
    before, start = len(read_log()), time.monotonic()
    while True:
        time.sleep(RULES["check_seconds"])
        seconds = time.monotonic() - start
        canary = summarize(read_log()[before:], "canary")
        decision = judge(canary, seconds >= RULES["watch_seconds"])
        print(f"{percent:>3}%  {seconds:>3.0f}초  요청 {canary['count']}건  오류 {canary['errors']}건"
              f"({canary['error_rate']:.1f}%)  p95 {canary['p95_ms']}ms  {decision}", flush=True)
        if decision != "기다리기":
            return decision, canary


def climb():
    """정한 비율을 차례로 올려요. 한 단계라도 통과하지 못하면 멈춰요."""
    for percent in RULES["steps"]:
        decision, canary = watch(percent)
        if decision != "통과":
            break
    return decision, percent, canary


def main(version):
    set_split(0)
    deploy("canary", version)
    decision = "중단"
    try:
        decision, percent, canary = climb()
    finally:
        if decision != "통과":
            set_split(0)
    if decision == "통과":
        deploy("stable", version)
        set_split(0)
    line = f"{version} {'배포 완료' if decision == '통과' else '되돌림(' + decision + ')'}, {percent}% 단계, "\
           f"요청 {canary['count']}건, 오류 {canary['errors']}건, p95 {canary['p95_ms']}ms"
    with open("releases.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {line}\n")
    print(line)
    if decision != "통과":
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1])

import json

records = [json.loads(line) for line in open("requests.jsonl", encoding="utf-8")]
ok = [r for r in records if r["status"] == "ok"]
errors = [r for r in records if r["status"] == "error"]
latencies = sorted(r["latency_ms"] for r in records)

print(f"요청 {len(records)}개, 실패 {len(errors)}개 ({len(errors) / len(records):.0%})")
print(f"가장 느린 요청 {latencies[-1]:,}ms, 가운데 {latencies[len(latencies) // 2]:,}ms")
print(f"출력 토큰 합계 {sum(r['tokens_out'] for r in ok)}")
for r in errors:
    print(f"실패 {r['request_id']} (trace {r['trace_id']}): {r['error']}")
for r in ok:
    for problem in r["problems"]:
        print(f"확인 필요 {r['request_id']}: {problem}")

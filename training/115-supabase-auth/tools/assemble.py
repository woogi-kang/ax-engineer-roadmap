"""out/res.json을 만들어요: python3 tools/assemble.py <캡처 폴더>. 키와 토큰은 넣지 않아요."""
import json, os, re, glob, sys
T = os.path.dirname(os.path.abspath(__file__))
C = sys.argv[1]  # 캡처를 모아 둔 폴더
def files(state):
    base = os.path.join(T, "pages", state)
    out = {}
    for p in sorted(glob.glob(base + "/**/*", recursive=True)):
        if os.path.isfile(p):
            out[os.path.relpath(p, base)] = open(p).read()
    return out
def strip_ts(log):
    return log
res = {
  "versions": {"next": "16.5.1", "react": "19.3.1", "@supabase/supabase-js": "2.120.0", "@supabase/ssr": "0.12.7",
               "supabase CLI": "3.6.0", "typescript": "5.9.3", "prettier": "3.10.3", "node": "26.14.0", "postgres": "17"},
  "note": "브라우저 없이 모은 실제 출력이에요. 개발 서버는 다른 실습과 포트가 겹치지 않게 3115번, 로컬 Supabase는 57321번에서 돌렸어요. 폼 제출은 tools/nojs.py(자바스크립트 없는 폼 POST), 표 직접 요청은 tools/rls_probe.mjs, DB 쪽은 psql로 모았어요.",
  "states": {s: {"files": files(s)} for s in sorted(os.listdir(os.path.join(T, "pages"))) if os.path.isdir(os.path.join(T, "pages", s))},
  "run": json.load(open(C + "/final.json")),
  "dev": {"final": open(C + "/final.dev.log").read()},
  "rls": json.load(open(C + "/rls.json")),
  "psql": {"orders_all": open(C + "/psql_all.txt").read(), "users": open(C + "/psql_users.txt").read(), "policies": open(C + "/psql_policies.txt").read()},
  "curl_orders": open(C + "/curl_orders.txt").read(),
  "mail": open(C + "/mailpit_c.txt").read(),
}
for l in open(C + "/claims.json"):
    res.setdefault("claims", []).append(json.loads(l))
for v in ["e_no_user_id", "e_getsession", "e_datenow", "e_proxy_in_app"]:
    res["dev"][v] = open(C + f"/{v}.dev.log").read()
for v in ["e_no_user_id", "e_getsession", "e_datenow"]:
    res.setdefault("variant_out", {})[v] = open(C + f"/{v}.out").read()
res["variant_out"]["confirm_on"] = open(C + "/confirm_on.out").read() + open(C + "/mailpit_list.txt").read()
res["variant_out"]["e_proxy_in_app"] = open(C + "/expiry_in_app.out").read()
res["variant_out"]["proxy_ok"] = open(C + "/expiry_ok.out").read()
res["dev"]["expiry_in_app"] = open(C + "/expiry_in_app.dev.log").read()
res["variant_note"] = {"confirm_on": "[auth.email] enable_confirmations = true로 바꾸고 다시 켠 뒤 찍었어요. 로컬은 Mailpit이 메일을 받아서 한 시간 2통 제한이 걸리지 않아요(그 제한은 custom SMTP를 켰을 때만 적용된다고 config에 적혀 있어요).",
                       "e_proxy_in_app": "jwt_expiry = 30으로 줄이고 proxy.ts를 app/ 안으로 옮긴 뒤, 로그인하고 35초, 50초, 65초에 /orders를 열었어요. refresh_token_reuse_interval은 기본값 10초예요."}
os.makedirs(T + "/out", exist_ok=True)
json.dump(res, open(T + "/out/res.json", "w"), ensure_ascii=False, indent=1)
print(len(json.dumps(res)))

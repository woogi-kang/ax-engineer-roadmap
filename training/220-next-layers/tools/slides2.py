# Slides of 풀스택 코드 구조 2강, part 3 to the end. Run through gen.py, which defines the helpers.
TESTF, PKG0, PKG1, TSC1, LINT1, MENU0 = F("rules/order.test.ts"), F("package.json", "start"), F("package.json"), F("tsconfig.json"), F("eslint.config.mjs"), F("data/menus.ts", "start")

# =====================================================================================================================
# part 3
# =====================================================================================================================
def cut(ls, keep, words="아래 줄은 줄였어요"):
    return ls[:keep] + [f"(… {words})"]


o = [sec("cantload")] + head(P3, "data/orders.ts는 Next.js 밖에서 열리지 않아요")
ls = out_of("load_data")
k0 = next(k for k, l in enumerate(ls) if l.startswith("Error [ERR"))
t = T(96, 200, 1728, [("cmd", SC["load_data"][0]["cmd"]), ("dim", "(경고 줄은 줄였어요)"), ("err", ls[k0]), ("dim", "(아래 줄은 줄였어요)")], 27, min_fs=26)
o.append(t.html())
o.append(t.box(1, t.find("'@/rules'"), "'@/rules'", ERR))
o.append(bar(96, 520, 1500, f"{m('@/')}는 TypeScript와 Next.js가 아는 줄임말이에요. Node.js는 몰라요", ERR, 1, 32))
o.append(bar(96, 620, 1500, f"고쳐도 {m('./menus')}에서 또 막히고, 그다음은 {m('next/cache')}예요", STO, 2, 32))
o.append(caption(760, "품절 검사가 여기 있을 때는 앱을 켜고 주문을 넣어 봐야 했어요", 3, INK, 36))
W("cantload", o, "규칙이 맞는지 시험하려면 지금까지는 앱을 켜야 했어요. data/orders.ts를 Node.js에서 바로 불러 보면 패키지 '@/rules'를 찾을 수 없다며 멈춰요. @/는 tsconfig.json에 적은 줄임말이라 Next.js 안에서만 통해요. 이 줄을 고치면 확장자를 안 적은 ./menus에서 멈추고, 그것도 고치면 menus.ts의 next/cache에서 멈춰요. 저장 코드는 이렇게 Next.js에 붙어 있어요. 그런데 규칙 파일이 부르는 것은 zod 하나예요. 규칙은 밖에서 돌려 볼 수 있어요." + f" 출력은 Node.js {V['node'][1:]}에서 받았고, 앞의 경고와 뒤의 경로 줄은 줄였어요.")

o = [sec("testfile")] + head(P3, "규칙 시험은 메뉴 두 줄이면 돼요")
it = at(TESTF, "모두 더해")
d = ed("rules/order.test.ts", [(1, at(TESTF, "품절이면") + 2), None, (it, len(TESTF))], 96, 180, 1230, 22, tid="tf")
o.append(d.html())
im = d.row(at(TESTF, "const menus"))
o.append(d.tint(1, im, 4, RUL, 0.30))
o.append(tag(1350, d.cy(im + 1) + 10, "시험에 쓸 메뉴예요", RUL, 1, 30))
o.append(d.boxw(2, d.row(at(TESTF, "./order.ts")), '"./order.ts"', OR))
o.append(tag(1350, d.cy(d.row(at(TESTF, "./order.ts"))), "확장자까지 적어요", OR, 2, 30))
o.append(tag(1350, d.cy(d.row(at(TESTF, "assert.throws"))), "OrderError가 나야 통과", INK, 3, 30))
o.append(tag(1350, d.cy(d.row(it + 1) + 1) + 16, "메뉴마다 10잔, 더하면 20잔", INK, 3, 30))
o.append(tag(1350, d.cy(d.row(len(TESTF) - 1)), "받으면 실패예요", INK, 3, 30))
o.append(why("node:test는 Node.js에 들어 있어서 설치할 것이 없어요. 타입은 Node.js가 떼고 실행해요."))
W("testfile", o, "규칙 파일 옆에 order.test.ts를 만들어요. node:test와 node:assert는 Node.js에 들어 있는 시험 도구예요. fillItems가 메뉴 목록을 인자로 받으니, 시험에서는 라떼와 모카 두 줄을 적어서 넘기면 돼요. 데이터베이스도 JSON 파일도 필요 없어요. 가격과 11잔을 보는 시험 두 개는 접었고, 전체 코드는 해설에 있어요. 불러올 때 ./order.ts처럼 확장자까지 적어요. Node.js는 파일 이름을 그대로 찾기 때문이에요. 26 버전은 타입을 스스로 떼어 내고 실행해서 따로 바꿀 필요도 없어요. 화면까지 시험하는 방법은 React와 Next.js 과목의 테스트 강의에서 다뤄요.")

o = [sec("settings")] + head(P3, "설정 두 곳이 Node.js와 tsc를 맞춰요")
dp = ed("package.json", [(1, 12)], 96, 196, 830, 24, tid="pk")
dt = ed("tsconfig.json", [(1, 3), None, (7, 10), None, (len(TSC1) - 1, len(TSC1))], 994, 196, 830, 24, tid="tc")
o += [dp.html(), dt.html()]
o.append(dp.boxw(1, dp.row(at(PKG1, '"type"')), '"type": "module"', RUL))
o.append(dp.boxw(1, dp.row(at(PKG1, '"test"')), '"test": "node --test rules/"', RUL))
o.append(dt.boxw(2, dt.row(at(TSC1, "allowImporting")), '"allowImportingTsExtensions": true', RUL))
y = max(dp.top + dp.h, dt.top + dt.h) + 40
o.append(bar(96, y, 800, f"없으면 {m('Module type … is not specified')}<br>경고가 나와요. import를 쓰는 파일이라고 알려요", OR, 1, 28))
o.append(bar(994, y, 800, f"없으면 {m('npx tsc')}가 {m('TS5097')} 오류를 내요.<br>.ts까지 적은 import를 허락하는 줄이에요", OR, 2, 28))
W("settings", o, "시험을 돌리기 전에 설정 두 곳을 고쳐요. package.json에는 type을 module로 적어요. 파일이 import를 쓴다는 뜻이에요. 없어도 시험은 돌지만 경고가 네 줄 나와요. scripts에는 test를 더해서 npm test로 돌려요. tsconfig.json에는 allowImportingTsExtensions를 켜요. 시험 파일에서 ./order.ts라고 확장자를 적었는데, 이 줄이 없으면 tsc가 TS5097 오류를 내요. Next.js 앱은 두 설정을 넣어도 그대로 켜지고 빌드돼요. 실습에서 직접 확인해요." + REAL + FOLD)

o = [sec("run")] + head(P3, "앱을 켜지 않고 규칙 네 가지를 확인했어요")
ls = [l for l in out_of("test_ok") if l.strip()]
t = T(96, 200, 1060, [("cmd", "npm test")] + [("ok" if l.startswith("✔") else "dim" if l.startswith(">") else "out", l) for l in ls if not re.match(r"ℹ (suites|cancelled|skipped|todo)", l)] , 30)
o.append(t.html())
o.append(t.lsp(1, t.find("✔"), 4, RUL))
o.append(lspot_off(2))
ms = float(re.search(r"duration_ms ([\d.]+)", SC["test_ok"][0]["out"]).group(1))
o.append(p(f"position:absolute;left:1240px;top:230px;font-size:130px;font-weight:900;line-height:1.1;color:{RUL};white-space:nowrap", f'{ms / 1000:.2f}<span style="font-size:60px">초</span>', COUNT(2)))
o.append(p(f"position:absolute;left:1240px;top:390px;width:580px;font-size:32px;line-height:1.5;color:{INK};word-break:keep-all", "서버도, JSON 파일도,<br>FastAPI도 켜지 않았어요", rise(2)))
o.append(caption(880, "ℹ 줄 가운데 0인 줄 네 개는 접었어요. 시간은 컴퓨터마다 달라요", None, SUB, 26))
W("run", o, f"npm test를 치면 시험 네 개가 통과했다고 나와요. 걸린 시간은 {ms / 1000:.2f}초예요. 앞에서는 99잔이 막히는지 보려고 앱을 켜고 장바구니를 채우고 curl을 쳤어요. 이제 규칙을 고칠 때마다 0.2초 안에 확인할 수 있어요. 물론 이 시험은 규칙만 봐요. 두 입구가 이 규칙을 정말 부르는지는 curl로 따로 확인했어요." + REAL)

o = [sec("breaktest")] + head(P3, "품절 검사를 끄면 시험이 바로 알려 줘요")
src = [l.replace("if (menu.soldOut) {", "if (false) {") for l in RULES]
n = at(src, "if (false)")
d = ed("rules/order.ts", [(n - 6, n + 4)], 96, 200, 1100, 26, src=src)
o.append(d.html())
o.append(d.boxw(1, d.row(n), "if (false)", ERR))
ls = out_of("test_break")
pick = [l for l in ls if re.match(r"[✖✔] .*ms\)$", l)][:4] + [next(l for l in ls if "AssertionError" in l).strip()]
t = T(96, 690, 1728, [("cmd", "npm test")] + [("err" if l.startswith(("✖", "Assert")) else "ok", l) for l in pick], 26, attrs=rise(2))
o.append(t.html())
o.append(t.under(3, t.find("AssertionError"), "Missing expected exception", OR))
o.append(tag(1230, d.cy(d.row(n)), "라떼를 받아 버려요", ERR, 1, 30))
W("breaktest", o, "시험이 정말 일을 하는지 일부러 고장 내 봐요. 품절을 보는 if의 조건을 false로 바꾸면 라떼 주문을 받아 버려요. npm test가 품절이면 막아요 줄에 X를 찍고, 나와야 할 예외가 안 나왔다고 알려 줘요. 앱을 켜서 라떼를 담아 보지 않아도 알 수 있어요. 확인했으면 menu.soldOut으로 되돌려요." + REAL + " 결과에서 다섯 줄만 옮겼어요." + FOLD.replace(" 코드의 ⋯ 줄은 접어 둔 자리이고,", ""))

o = [sec("fence")] + head(P3, "규칙 파일이 부르면 안 되는 것을 ESLint에 적어요")
af = at(LINT1, 'files: ["rules')
d = ed("eslint.config.mjs", [(af - 4, af + 14)], 96, 190, 1230, 23, tid="es")
o.append(d.html())
o.append(d.under(1, d.row(af), '"rules/**/*.ts"', RUL))
o.append(tag(1350, d.cy(d.row(af)), "rules 폴더에만 걸어요", RUL, 1, 28))
ig = d.row(at(LINT1, "group:"))
o.append(d.lsp(2, ig, 1, ERR))
o.append(tag(1350, d.cy(ig), "화면, 다른 폴더, 파일", ERR, 2, 28))
o.append(lspot_off(3))
o.append(tag(1350, d.cy(d.row(at(LINT1, "message:"))) + 14, "걸리면 보여 줄 말", INK, 3, 28))
o.append(why("\"규칙은 바깥을 모른다\"는 약속은 잊기 쉬워요. 적어 두면 npm run lint가 매번 봐 줘요."))
W("fence", o, "1강에서는 파이썬 시험 하나가 order_rules.py의 import를 읽었어요. 자바스크립트에는 ESLint가 이미 있으니 규칙 하나만 더해요. no-restricted-imports는 불러오면 안 되는 이름을 적는 규칙이에요. files에 rules 폴더를 적어서 다른 폴더에는 걸리지 않아요. group에는 next와 react, @/와 ../로 시작하는 다른 폴더, 파일을 읽는 fs를 적었어요. 여기 적은 이름만 막으니, 데이터베이스 도구를 새로 깔면 그 이름도 더해요. 같은 폴더의 ./order.ts는 부를 수 있어요. message에 까닭을 적어 두면 처음 보는 사람도 왜 막혔는지 알아요. ESLint는 create-next-app이 이미 넣어 두었어요.")

o = [sec("breaklint")] + head(P3, "next/cache를 부르는 순간 규칙은 다시 Next.js에 묶여요")
ls = out_of("lint_bad")
t = T(96, 196, 1728, [("cmd", "npx eslint rules")] + [("err" if "error" in l else "warn" if "warning" in l else "out", re.sub(r"\s{3,}", "   ", l)) for l in ls if l.strip()], 26, title="터미널 · rules/order.ts 맨 위에 import { updateTag } from \"next/cache\"를 더한 뒤")
o.append(t.html())
o.append(t.under(1, t.find("규칙은 화면과"), "규칙은 화면과 저장을 몰라요", OR))
ls2 = out_of("test_next")
e2 = next(l for l in ls2 if l.startswith("Error [ERR"))
y = t.y + t.h + 50
t2 = T(96, y, 1728, [("cmd", "npm test"), ("dim", "(앞 줄은 줄였어요)"), ("err", e2), ("dim", "(아래 줄은 줄였어요)")], 26, attrs=rise(2), min_fs=26)
o.append(t2.html())
o.append(caption(t2.y + t2.h + 40, "이번에는 시험도 멈췄지만, 늘 막아 주는 것은 ESLint예요", 3, INK, 32))
W("breaklint", o, "약속을 어겨 봐요. 주문이 들어오면 화면 캐시도 비우고 싶어서 규칙 파일 맨 위에 next/cache를 불렀다고 해요. ESLint가 우리가 적은 말 그대로 규칙은 화면과 저장을 몰라요라고 알려 줘요. npm test도 멈춰요. Node.js가 확장자 없는 next/cache를 찾지 못해서예요. next/cache.js라고 적으면 시험은 통과해 버려요. 그래서 시험이 아니라 ESLint에 맡겨요. 캐시를 비우는 일은 입구인 actions.ts가 하면 돼요. 확인했으면 더한 줄을 지워요. ../data/menus를 불러도 같은 오류가 나와요." + REAL)

# =====================================================================================================================
# part 4
# =====================================================================================================================
o = [sec("callers")] + head(P4, "메뉴가 필요한 곳은 모두 getMenus를 불러요")
CA = [("/menu", "app/menu/page.tsx"), ("/menu/1", "app/menu/[id]/page.tsx"), ("/admin", "app/admin/page.tsx"), ("GET /api/menus", "app/api/menus/route.ts"), ("sitemap", "app/sitemap.ts"), ("주문 넣기", "data/orders.ts")]
for k, (a_, f_) in enumerate(CA):
    y = 200 + k * 118
    c = STO if k == 5 else ENT
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:560px;height:96px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {c};padding:0 26px;display:flex;flex-direction:row;align-items:center;gap:14px">'
             + p(f"width:216px;flex:none;font-size:26px;font-weight:900;color:{c};white-space:nowrap", a_) + p(f"font-family:{MONO};font-size:19px;color:{SUB};white-space:nowrap", f_) + '</div>')
    o.append(arrow(664, y + 48, 838, 545, GRAY, None, 3, 12))
o.append(nbox(850, 440, 400, 210, "getMenus()", STO, "data/menus.ts", tid="gm", fs=42, sfs=28, mono=True, fill="#F8F1EA"))
o.append(nbox(1440, 260, 384, 150, "menus.json", GRAY, "지금까지", 1, fs=34, sfs=26, mono=True, dash=True))
o.append(nbox(1440, 680, 384, 170, "카페 API", STO, "1강의 FastAPI<br>GET /menus", 2, fs=38, sfs=26))
o.append(arrow(1260, 500, 1430, 370, GRAY, 1, 4, 16, dash=True))
o.append(arrow(1260, 590, 1430, 730, STO, 2, 6, 20))
o.append(pulse(2, "gm"))
o.append(caption(940, "이 함수의 속만 바꾸면 왼쪽 여섯 곳은 그대로예요", 3, STO, 34))
W("callers", o, "이번에는 저장을 바꿔요. 메뉴를 읽는 곳은 여섯 군데예요. 메뉴 화면, 메뉴 하나를 보는 화면, 관리 화면, 메뉴 API, 사이트맵, 그리고 주문을 넣을 때예요. 모두 data/menus.ts의 getMenus를 불러요. 그 함수가 지금은 JSON 파일을 읽어요. 이것을 1강에서 만든 카페 API로 바꿔요. Supabase와 Firebase 과목에서 data/menus.ts의 함수 이름은 두고 속만 바꿨던 것을 떠올려 봐요. 그때와 같은 일이에요. 왼쪽 여섯 곳이 정말 그대로인지 끝에서 확인해요.")

o = [sec("api")] + head(P4, "카페 API의 모양을 타입으로 받아 와요")
r = SC["openapi"][1]
t = T(96, 196, 1728, [("cmd", "npm install -D openapi-typescript"), ("cmd", r["cmd"])] + [("ok", re.sub(r"[✨🚀]\s*", "", l)) for l in r["out"].split("\n") if l.strip()], 26)
o.append(t.html())
API = CODE["cafe-api"].split("\n")
am = [k + 1 for k, l in enumerate(API) if l.strip() == "Menu: {"][0]
keep = [am] + [k for k in range(am + 1, am + 10) if not API[k - 1].strip().startswith("/**")]
src = [API[k - 1][4:] for k in keep]
d = Ed(96, t.y + t.h + 40, 900, src, fname="cafe-api.d.ts", fs=28, nums=keep, path="next-layers › lib › cafe-api.d.ts")
o.append(d.html())
o.append(arrow(1330, d.top + 110, 1010, d.top + 110, STO, 1, 5, 18))
o.append(nbox(1340, d.top + 40, 484, 150, "/openapi.json", STO, "FastAPI가 models.py에서 만든 설명", 1, fs=36, sfs=24, mono=True))
o.append(tag(1040, d.top + 250, "손으로 적지 않고 명령으로 만들어요", INK, 2, 28, lead=False))
o.append(why("모양을 손으로 옮겨 적으면 API가 바뀐 것을 모르고 지나가요. 다시 만들면 tsc가 달라진 곳을 찾아요."))
W("api", o, "카페 API가 돌려주는 메뉴가 어떤 모양인지 타입으로 받아요. FastAPI는 /openapi.json에 주소와 모양을 스스로 적어 둬요. FastAPI 3강에서 /docs가 읽던 그 파일이에요. openapi-typescript가 이 파일을 읽어 lib/cafe-api.d.ts를 만들어요. 안에서 Menu를 찾으면 id, name, price, soldOut 네 칸이에요. API가 바뀌면 같은 명령을 다시 쳐요. 카페 API가 8000번에서 켜져 있어야 해요. 설치할 때 npm warn ERESOLVE가 길게 나오는데, ESLint 버전 안내라서 그대로 둬도 돼요." + f" 출력은 openapi-typescript {V['openapi-typescript']}로 받은 결과이고, 그림 글자는 뺐어요. 만든 파일의 설명 주석 줄은 접었어요.")

o = [sec("swap")] + head(P4, "data/menus.ts의 속만 바꿔요")
a4 = at(MENU1, "function toMenu"); z4 = at(MENU1, "return menus.map(toMenu)") + 1
d = ed("data/menus.ts", [(12, 12), None, (a4, z4)], 96, 190, 1230, 25, tid="sw")
o.append(d.html())
o.append(d.under(1, d.row(at(MENU1, "export async function getMenus")), "getMenus(): Promise<Menu[]>", OR))
o.append(tag(1350, d.cy(d.row(at(MENU1, "export async function getMenus"))), "이름과 돌려주는 모양은<br>그대로예요", OR, 1, 28, w=480))
i = d.row(at(MENU1, "const res = await fetch"))
o.append(d.tint(2, i, 1, STO, 0.45))
o.append(tag(1350, d.cy(i), "파일 대신 API에 물어요", STO, 2, 28))
i = d.row(at(MENU1, "function toMenu"))
o.append(d.tint(3, i, 3, RUL if False else BL, 0.30))
o.append(tag(1350, d.cy(i + 1), "API의 메뉴를<br>우리 메뉴로 바꿔요", BL, 3, 28, w=480))
o.append(why("주소는 .env.local의 CAFE_API_URL에 있어요. 배포한 곳에서는 주소만 바꿔 적으면 돼요."))
W("swap", o, "data/menus.ts를 고쳐요. getMenus라는 이름과 Menu 배열을 돌려준다는 약속은 그대로 둬요. readFile로 JSON을 읽던 자리에서 카페 API에 fetch로 물어요. use cache와 cacheTag도 그대로라서 메뉴 화면의 캐시는 전처럼 돌아요. 위쪽의 toMenu는 API가 준 메뉴를 우리 앱의 메뉴로 바꾸는 함수예요. 왜 필요한지는 다음 장에서 봐요. 바깥에서 온 모양을 안쪽 모양으로 바꾸는 일은 이렇게 경계에서 한 번만 해요." + FOLD)

o = [sec("image")] + head(P4, "빠진 사진 칸은 tsc가 찾아 줘요")
ls = out_of("tsc_image")
t = T(96, 196, 1728, [("cmd", "npx tsc --noEmit")] + [("err", l) for l in ls], 26, min_fs=26, title="터미널 · return menus;라고만 적었을 때")
o.append(t.html())
o.append(t.box(1, t.find("Property 'image'"), "Property 'image' is missing", ERR))
y = t.y + t.h + 60
W1 = 190
for j, (ttl, cols, c) in enumerate((("카페 API의 메뉴", ["id", "name", "price", "soldOut"], STO), ("우리 앱의 메뉴", ["id", "name", "price", "soldOut", "image"], ENT))):
    yy = y + j * 200
    o.append(p(f"position:absolute;left:96px;top:{yy + 22}px;font-size:30px;font-weight:900;color:{c};white-space:nowrap", ttl))
    for k, n_ in enumerate(cols):
        hot = n_ == "image"
        o.append(p(f"position:absolute;left:{400 + k * (W1 + 20)}px;top:{yy}px;width:{W1}px;height:84px;line-height:78px;box-sizing:border-box;border-radius:12px;border:3px solid {ERR if hot else c};background:{'#FCEBEB' if hot else '#FFFFFF'};font-family:{MONO};font-size:28px;font-weight:700;color:{ERR if hot else c};text-align:center", n_))
o.append(arrow(420 + 1.5 * W1, y + 92, 420 + 1.5 * W1, y + 190, GRAY, 2, 5, 18))
o.append(label(500 + 1.5 * W1, y + 142, "toMenu", OR, 2, 28, True))
o.append(tag(1470, y + 242, "사진은 우리 앱에 있어요", ERR, 2, 28))
o.append(caption(y + 330, "번호를 보고 /images/mocha.jpg 같은 주소를 붙여 주면 tsc가 조용해져요", 3, INK, 32))
W("image", o, "API가 준 메뉴를 그대로 돌려주면 어떻게 될까요? tsc가 Menu에는 image가 있어야 하는데 없다고 알려 줘요. 카페 API의 표에는 사진 칸이 없어요. 사진은 이 앱의 public/images에 있으니, toMenu가 번호를 보고 사진 주소를 붙여요. 타입을 손으로 적었다면 이 차이를 화면이 깨진 뒤에 알았을 거예요. 타입은 만들 때의 모양을 알려 줄 뿐, 실행할 때 정말 그런 값이 왔는지까지 보지는 않아요. 두 앱을 함께 만들지 않는다면 zod로도 검사해요." + REAL + " 이때는 옛 코드가 파일에 아직 남아 있어서 줄 번호가 앞 장보다 커요.")

o = [sec("proof")] + head(P4, "카페 API에서 값을 바꾸면 주문 합계도 바뀌어요")
pr = SC["price"]
t = T(96, 196, 1180, [("cmd", pr[0]["cmd"]), ("out", pr[0]["out"]), ("cmd", pr[1]["cmd"]), ("out", pr[1]["out"]), ("cmd", pr[2]["cmd"]), ("out", pr[2]["out"])], 24, min_fs=24, title="터미널")
o.append(t.html())
o.append(tag(1300, t.cy(0), "모카를 6,000원으로", STO, None, 28))
o.append(tag(1300, t.cy(t.find("redis-cli")), "카페 API의 캐시 비우기", STO, None, 28))
o.append(tag(1300, t.cy(t.find("revalidate")), "Next.js의 캐시 비우기", ENT, None, 28))
y = t.y + t.h + 44
got = json.loads(pr[3]["out"].split("\n")[0])
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:{y}px;width:800px;height:226px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {STO};padding:26px 34px">'
         + p(f"font-size:28px;font-weight:700;color:{STO}", "POST /api/orders로 모카 2잔") + p(f"margin-top:10px;font-size:64px;font-weight:900;color:{INK}", f"{got['total']:,}원") + p(f"font-size:26px;color:{SUB}", f"{got['items'][0]['price']:,}원 두 잔. 옮기기 전에는 11,000원이었어요") + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:940px;top:{y}px;width:884px;height:226px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {RUL};padding:26px 34px">'
         + p(f"font-size:28px;font-weight:700;color:{RUL}", "메뉴를 옮기며 고친 파일") + p(f"margin-top:10px;font-size:64px;font-weight:900;color:{INK}", "1개") + p(f"font-size:26px;color:{SUB}", "data/menus.ts. 새로 생긴 파일은 lib/cafe-api.d.ts") + '</div>')
o.append(caption(y + 266, "화면 파일과 규칙 파일은 한 줄도 안 고쳤어요", 3, RUL, 34))
W("proof", o, f"정말 카페 API의 메뉴를 쓰는지 값을 바꿔 확인해요. 데이터베이스에서 모카를 6,000원으로 바꾸고, 두 앱의 캐시를 비워요. 카페 API는 메뉴를 Redis에 60초 동안 담아 두고, Next.js는 use cache로 담아 둬요. 그다음 모카 2잔을 주문하니 합계가 {got['total']:,}원이에요. 메뉴를 옮기면서 고친 파일은 data/menus.ts 하나예요. 화면과 규칙은 저장이 바뀐 것을 몰라요. 확인했으면 5,500원으로 되돌려요. API에서 메뉴를 고치는 정식 길은 PUT /menus/3이고 관리자 로그인이 필요해서, 여기서는 표를 바로 고쳤어요." + REAL)

o = [sec("half")] + head(P4, "읽기만 옮기면 품절 버튼이 헛돌아요")
hf = SC["half"]
o.append(nbox(96, 230, 420, 130, "관리 화면", ENT, "모카를 품절로", fs=34, sfs=26))
o.append(nbox(750, 230, 420, 130, "menus.json", STO, "soldOut: true로 바뀜", 1, fs=34, sfs=26, mono=True))
o.append(arrow(526, 295, 740, 295, ENT, 1, 5, 18))
o.append(label(633, 258, "쓰기", ENT, 1, 26))
o.append(nbox(96, 440, 420, 130, "손님 주문", ENT, "모카 1잔", 2, fs=34, sfs=26))
o.append(nbox(750, 440, 420, 130, "카페 API", STO, "여기 모카는 아직 판매 중", 2, fs=34, sfs=26))
o.append(arrow(526, 505, 740, 505, ENT, 2, 5, 18))
o.append(label(633, 468, "읽기", ENT, 2, 26))
o.append(p(f"position:absolute;left:1240px;top:270px;width:584px;font-size:34px;line-height:1.5;font-weight:900;color:{ERR};word-break:keep-all", "쓰는 곳과 읽는 곳이<br>달라졌어요", fade(3)))
o.append(p(f"position:absolute;left:900px;top:360px;width:120px;height:80px;line-height:80px;text-align:center;font-size:64px;font-weight:900;color:{ERR}", "≠", fade(3)))
t = T(96, 640, 1728, [("cmd", hf[2]["cmd"])] + [("ok" if l.startswith("HTTP") else "out", l) for l in hf[2]["out"].split("\n")], 26, min_fs=26)
o.append(t.html())
o.append(t.box(3, t.find("HTTP 201"), "HTTP 201", ERR))
o.append(caption(t.y + t.h + 36, "버튼은 눌렸고 오류도 없는데, 품절로 바꾼 모카가 팔려요", 4, ERR, 34))
W("half", o, "getMenus만 바꾸고 끝내면 조용한 문제가 생겨요. 관리 화면의 품절 버튼은 toggleMenuSoldOut을 부르고, 이 함수는 아직 menus.json에 적어요. 파일에는 soldOut이 true로 바뀌었어요. 그런데 주문은 카페 API의 메뉴를 읽으니 모카가 그대로 팔려요. 오류가 하나도 안 나와서 더 찾기 어려워요. 저장을 옮길 때는 읽는 함수와 쓰는 함수를 함께 옮겨야 해요." + REAL + " 품절 버튼은 관리 화면이 보내는 것과 같은 요청으로 눌렀어요.")

o = [sec("closed")] + head(P4, "아직 못 옮긴 쓰기는 문을 닫아 둬요")
a5 = at(MENU1, "export async function addMenu")
d = ed("data/menus.ts", [(a5, len(MENU1))], 96, 196, 1300, 26, tid="cl")
o.append(d.html())
o.append(d.lsp(1, d.row(at(MENU1, "품절은 카페 API")), 1, ERR))
o.append(lspot_off(2))
lg = FACTS["closed_log"]
err = next(l for l in lg if "Error:" in l); post_ = next(l for l in lg if "POST /admin" in l)
t = T(96, d.top + d.h + 50, 1300, [("err", err.strip()), ("out", re.sub(r" \(.*", "", post_.strip()))], 28, title="터미널 · npm run dev", attrs=rise(2))
o.append(t.html())
o.append(tag(1430, t.cy(0), "까닭이 바로 보여요", OR, 2, 30))
o.append(bar(96, t.y + t.h + 60, 1600, "메뉴 고치기는 카페 API에서 관리자로 로그인해야 해요. 이 앱에 로그인을 붙일 때 두 함수를 마저 옮겨요", INK, 3, 30))
W("closed", o, "카페 API에서 메뉴를 고치려면 관리자 로그인이 필요해요. 오늘은 거기까지 가지 않으니 addMenu와 toggleMenuSoldOut이 오류를 던지게 해요. 품절 버튼을 누르면 화면에는 서버에 저장하지 못해서 되돌렸어요라고 나오고, 개발 서버에는 3번 메뉴의 품절은 카페 API에서 바꿔요라고 나와요. 되는 척하는 버튼보다 멈추는 버튼이 나아요. 손님에게 보이는 앱이라면 버튼도 숨겨요. data/menus.json은 이제 아무도 읽지 않으니 지워도 돼요." + REAL + " 오류의 나머지 줄과 걸린 시간의 자세한 내역은 줄였어요.")

o = [sec("status")] + head(P4, "같은 상태를 두 앱이 다르게 불러요")
SA = CODE["status"].rstrip("\n").split("\n")
d = Ed(96, 196, 960, SA, fname="order-status.ts", fs=23, path="next-layers › data › order-status.ts")
o.append(d.html())
o.append(nbox(1130, 210, 694, 100, "준비 중 · 완료", ENT, None, None, fs=36))
o.append(p(f"position:absolute;left:1130px;top:320px;font-size:25px;color:{SUB}", "우리 앱 · rules/order.ts"))
o.append(nbox(1130, 390, 694, 100, "접수 · 완료", STO, None, None, fs=36))
o.append(p(f"position:absolute;left:1130px;top:500px;font-size:25px;color:{SUB}", "카페 API · /openapi.json에서 온 타입"))
t = T(96, d.top + d.h + 36, 1728, [("cmd", "npx tsc --noEmit")] + [("err", l) for l in out_of("tsc_status")], 25)
o.append(t.html())
o.append(t.box(1, t.find("Type '\"준비 중\"'"), "'\"준비 중\"'", ERR))
o.append(bar(96, t.y + t.h + 34, 1728, f"고치기: {m('return status === \"준비 중\" ? \"접수\" : status;', RUL)}", RUL, 2, 28))
o.append(caption(t.y + t.h + 110, "오늘은 눈으로만 봐요. 이 파일은 주문을 옮기는 날 만들어요", 3, INK, 32))
W("status", o, "메뉴 다음으로 주문을 옮긴다면 무엇이 걸릴까요? 상태의 이름이 달라요. 우리 앱은 새 주문을 준비 중이라고 부르고, 카페 API는 접수라고 불러요. 두 타입을 이어 보면 tsc가 준비 중은 접수나 완료가 아니라고 알려 줘요. 사진처럼 경계에서 말을 바꾸는 함수를 두면 돼요. 오늘은 주문을 옮기지 않으니 이 파일은 화면으로만 보고 실습에서는 만들지 않아요. 아직 부르는 곳이 없는 코드를 미리 만들어 두면, 다음 사람은 이게 쓰이는 줄 알아요. 주문까지 옮기려면 로그인이 필요하고, 카페 API는 메뉴를 한 번에 하나씩 받아서 고칠 것이 더 많아요." + REAL)

# =====================================================================================================================
# part 5
# =====================================================================================================================
o = [sec("owner")] + head(P5, "주문을 저장하는 앱이 규칙의 주인이에요")
o.append(table(96, 200, 1728, [("무엇", 440), ("지금", 620), ("주문까지 카페 API로 옮기면", 668)],
               [["10잔이 넘으면 막는 곳", "Next.js 서버의 " + m("rules/order.ts", RUL), "FastAPI의 " + m("order_rules.py", RUL)],
                ["Next.js의 검사", "받을지 정해요", "손님이 빨리 알게 돕는 용도"],
                ["말을 바꾸는 자리", m("data/menus.ts", STO) + "의 메뉴", m("data/", STO) + "의 메뉴, 주문, 상태"],
                ["10이라는 숫자", "두 앱에 하나씩 적혀 있어요", "FastAPI의 것이 기준이에요"]],
               30, 118, rattrs={k: rise(k + 1) for k in range(4)}))
o.append(caption(800, "두 앱이 같은 규칙을 적게 되면, 어느 앱이 주인인지부터 정해요", 4, RUL, 36))
W("owner", o, "1강의 FastAPI에도 MAX_QTY = 10이 있고, 오늘 만든 rules/order.ts에도 있어요. 한 앱 안에서는 한 번만 적게 됐지만 앱이 둘이라 두 번이에요. 지금은 주문을 Next.js가 저장하니까 rules/order.ts가 주인이에요. 주문까지 카페 API로 옮기면 저장하는 쪽인 FastAPI가 주인이 돼요. 그때 Next.js의 검사는 손님이 빨리 알게 돕는 용도로 남아요. 숫자가 달라지면 Next.js는 되고 FastAPI는 안 되는 주문이 생기니, FastAPI의 답을 화면에 그대로 보여 주는 길은 꼭 남겨 둬요.")

o = [sec("cost")] + head(P5, "얻은 것과 낸 것을 나란히 놓아요")
GOT = [("규칙을 고칠 곳", "2곳", "1곳"), ("규칙 확인", "앱 켜고 주문", "0.2초"), ("저장을 바꿀 때 고친 파일<br>(data/를 나눠 둔 덕분)", "", "1개")]
o.append(p(f"position:absolute;left:96px;top:200px;font-size:36px;font-weight:900;color:{RUL}", "얻은 것"))
o.append(p(f"position:absolute;left:1010px;top:200px;font-size:36px;font-weight:900;color:{COST}", "낸 것", fade(4)))
for k, (a_, b_, c_) in enumerate(GOT):
    y = 270 + k * 190
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:814px;height:160px;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:24px">'
             + p(f"width:330px;flex:none;font-size:30px;line-height:1.4;color:{INK};word-break:keep-all", a_)
             + (p(f"font-size:30px;color:{SUB};white-space:nowrap", b_ + " →") if b_ else "")
             + p(f"font-size:60px;font-weight:900;color:{RUL};white-space:nowrap", c_) + '</div>')
PAY = [("열어 볼 파일", "주문 하나를 이해하려면 입구, 규칙, 저장 세 파일을 봐요"), ("말을 바꾸는 코드", "사진 주소, 상태 이름처럼 앱마다 다른 것을 맞춰 줘야 해요"), ("약속을 지키는 장치", "ESLint 설정 16줄과 시험 파일이 늘었어요")]
for k, (a_, b_) in enumerate(PAY):
    y = 270 + k * 190
    o.append(f'<div{rise(4)}{DELAY(k * 90)} style="position:absolute;left:1010px;top:{y}px;width:814px;height:160px;border-top:2px solid {LINE};display:flex;flex-direction:column;justify-content:center;gap:8px">'
             + p(f"font-size:32px;font-weight:900;color:{COST}", a_) + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", b_) + '</div>')
o.append(caption(890, "입구가 하나뿐이고 규칙도 없다면 낸 것만 남아요", 5, INK, 34))
W("cost", o, "나누기는 공짜가 아니에요. 규칙을 고칠 곳이 두 곳에서 한 곳이 됐고, 0.2초 만에 확인할 수 있고, 메뉴 저장을 옮길 때 파일 하나만 고쳤어요. 마지막 것은 Next.js 과목에서 이미 모든 화면이 getMenus를 부르게 해 둔 덕분이에요. 대신 주문 하나를 이해하려면 actions.ts, rules/order.ts, data/orders.ts를 차례로 열어야 해요. 앱마다 모양이 달라 바꿔 주는 코드도 생겼어요. 방향을 지키려고 ESLint 설정과 시험도 더했어요. 이 비용은 나누는 순간 바로 내고, 이득은 고칠 일이 생길 때 돌아와요.")

o = [sec("dont")] + head(P5, "나누지 않고 그대로 둔 곳도 있어요")
o.append(table(96, 200, 1728, [("이런 코드", 560), ("오늘 둔 자리", 560), ("언제 옮기나요", 608)],
               [["메뉴 이름과 가격 검사", m("app/admin/actions.ts", ENT) + " 안에 그대로", "메뉴를 넣는 입구가 하나 더 생길 때"],
                ["메뉴 이름으로 찾기, 가격순 정렬", m("app/menu/page.tsx", ENT) + " 안에 그대로", "다른 화면에서도 같은 순서가 필요할 때"],
                ["주문 상태 바꾸기", m("data/orders.ts", STO) + "의 함수 그대로", "완료한 주문을 못 되돌리게 막을 때"]],
               30, 150, rattrs={k: rise(k + 1) for k in range(3)}))
o.append(caption(820, "입구가 둘 이상이거나, 규칙이 늘어날 때 나눠요", 4, RUL, 40))
o.append(p(f"position:absolute;left:96px;top:895px;width:1700px;font-size:30px;line-height:1.5;color:{SUB};word-break:keep-all", "한 화면에서만 쓰는 조회를 규칙 폴더로 옮기면, 읽을 때 파일만 하나 더 열게 돼요", rise(4)))
W("dont", o, "오늘 손대지 않은 곳이 더 많아요. 메뉴를 추가할 때의 이름과 가격 검사는 관리 화면의 Server Action 하나만 써요. 입구가 하나라 갈라질 일이 없으니 그대로 둬요. 메뉴 화면의 검색과 정렬도 그 화면에서만 써요. 옮기면 넘겨주기만 하는 함수가 생기고 찾기만 어려워져요. 주문 상태를 바꾸는 함수에는 아직 규칙이 없어요. 완료한 주문은 되돌릴 수 없다는 규칙이 생기는 날 rules로 옮겨요. 1강에서 메뉴 파일을 나누지 않은 것과 같은 까닭이에요.")

o = [sec("names")] + head(P5, "다른 곳에서는 이렇게 나눠요")
o.append(table(96, 190, 1728, [("어디", 470), ("권하는 모양", 760), ("오늘 한 것과 견주면", 498)],
               [["Next.js 문서 · 데이터 보안", "새 프로젝트에는 데이터를 다루는 층(Data Access Layer)을 따로 두라고 권해요. 로그인 확인도 거기서 해요", m("data/", STO) + " 폴더가 이 자리예요"],
                ["Next.js 문서 · 프로젝트 구조", "폴더를 어떻게 나눌지는 정해 주지 않아요", m("rules/", RUL) + "는 우리가 정한 이름이에요"],
                ["Supabase·Firebase 과목", "함수 이름은 두고 " + m("data/menus.ts", STO) + "의 속만 바꿨어요", "같은 방법이에요. 이번에는 규칙도 뗐어요"],
                ["Feature-Sliced Design", "app, pages, features, entities, shared 같은 층과 기능으로 함께 나눠요", "층이 더 많아요. Next.js의 app, pages와 이름이 겹쳐요"]],
               27, 150, rattrs={k: rise(k + 1) for k in range(4)}))
o.append(caption(930, "이름은 달라도 묻는 것은 같아요. 이 파일은 무엇을 몰라도 되나요?", 4, RUL, 34))
W("names", o, "같은 생각을 다르게 부르는 곳들이에요. Next.js 공식 문서는 데이터 보안 글에서 새 프로젝트라면 데이터를 다루는 층을 따로 두라고 권해요. 거기서 로그인과 권한까지 확인하고, 화면에 필요한 칸만 돌려주라고 해요. 폴더 구조는 정해 주지 않아요. Feature-Sliced Design은 프런트엔드에서 많이 쓰는 나누기예요. 층과 기능을 함께 나눠서 파일이 더 많아지고, app과 pages라는 이름이 Next.js와 겹쳐서 따로 맞춰야 해요. 이 과목은 세 칸까지만 해요. 회사에 이미 정한 모양이 있으면 그 모양을 따라요. Next.js 문서는 16.5.1에 들어 있는 글을 읽었어요(2026-12-30).")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head(PW, "막힐 때 보는 표")
TR = [("99잔이 여전히 201이에요", "route.ts에 옛 OrderSchema가 남았어요", "두 입구 모두 @/rules/order에서 불러와요"),
      ("TS5097 … '.ts' extension", "시험 파일에서 확장자를 적었어요", "tsconfig.json에 allowImportingTsExtensions"),
      ("Cannot find module '…/next/cache'", "규칙 파일이 Next.js를 불러요", "그 줄을 입구로 옮겨요"),
      ("TypeError: fetch failed", "카페 API가 꺼져 있어요", "cafe-layers에서 uv run fastapi run"),
      ("Failed to parse URL from undefined", ".env.local에 주소가 없어요", "CAFE_API_URL을 적고 서버를 다시 켜요"),
      ("메뉴를 바꿨는데 화면이 그대로예요", "캐시에 옛 메뉴가 있어요", "/api/revalidate/menus를 한 번 열어요")]
o.append(table(96, 190, 1728, [("보이는 것", 640), ("까닭", 520), ("할 일", 568)], [list(r_) for r_ in TR], 27, 112, colors={(k, 0): ERR for k in range(6)}))
W("trouble", o, "실습하다 막히면 이 표를 봐요. 첫 줄이 가장 흔해요. 규칙 파일을 만들고 한쪽 입구만 고치면 처음 장면이 그대로 나와요. fetch failed는 카페 API를 안 켰을 때, undefined/menus는 .env.local에 CAFE_API_URL이 없을 때 개발 서버 터미널에 나와요. 카페 API의 캐시는 60초 뒤에 스스로 비워져요. 오류 문구는 실제로 그 상황을 만들어 받은 것이에요.")

o = [sec("recap")] + head(PW, "오늘 바뀐 앱을 한 장으로 봐요")
Q = [("입구", ENT, ["app/cart/actions.ts", "app/api/orders/route.ts", "app/menu/page.tsx"], "꺼내고 답하기"),
     ("규칙", RUL, ["rules/order.ts", "rules/order.test.ts"], "10잔, 품절, 합계"),
     ("저장", STO, ["data/orders.ts", "data/menus.ts", "lib/cafe-api.d.ts"], "읽고 쓰기, 말 바꾸기")]
for k, (n_, c, fl, s_) in enumerate(Q):
    x = 96 + k * 630
    o.append(f'<div style="position:absolute;left:{x}px;top:190px;width:468px;height:330px;box-sizing:border-box;border-radius:20px;background:{"#EEF7F1" if k == 1 else "#FFFFFF"};border:4px solid {c};padding:30px 32px;display:flex;flex-direction:column;gap:16px">'
             + p(f"font-size:42px;font-weight:900;color:{c}", n_) + p(f"font-size:26px;color:{INK}", s_) + "".join(p(f"font-family:{MONO};font-size:25px;font-weight:700;color:{SUB}", f_) for f_ in fl) + '</div>')
o.append(arrow(572, 380, 718, 380, INK, None, 6, 22))
o.append(arrow(1348, 380, 1202, 380, INK, None, 6, 22))
o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{GRAY}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M330,528 L330,572 L1590,572 L1590,534"/><path d="M1578,548 L1590,530 L1602,548"/></g></svg>')
o.append(label(960, 572, "규칙에서 나가는 화살표는 없어요", RUL, None, 28))
Z = [("바꿔 보기", "MAX_QTY를 12로 바꾸고 npm test가 어디서 걸리는지 봐요"), ("지키기", "규칙을 고치면 npm test와 npm run lint를 돌려요"), ("다음 강의", "에이전트에게 이 구조를 알려 주고 규칙을 고치게 해요")]
for k, (a_, b_) in enumerate(Z):
    y = 620 + k * 100
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:92px;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:260px;flex:none;font-size:32px;font-weight:900;color:{RC}", a_) + p(f"font-size:32px;color:{INK}", b_) + '</div>')
W("recap", o, "오늘은 같은 앱의 파일 자리를 바꿨어요. 입구는 받은 것을 꺼내고 답을 만들고, 규칙은 10잔과 품절과 합계를 정하고, 저장은 읽고 쓰면서 바깥의 말을 우리 말로 바꿔요. 입구가 저장을 부르기도 하지만, 규칙에서 나가는 화살표는 하나도 없어요. 끝나기 전에 MAX_QTY를 12로 바꾸고 npm test를 돌려 봐요. 11잔은 막아요 시험이 실패해요. 규칙이 바뀌었으니 시험의 숫자도 함께 고쳐야 해요. 다음 강의에서는 코딩 에이전트에게 규칙의 자리를 알려 주고, 고친 뒤에 방향 시험이 저절로 돌게 해요.")

# ---------- toc and deck.json ----------
FIRST = ["onedoor", "doors", "cantload", "callers", "owner"]
LAST = ["soldout", "screen", "breaklint", "status", "names"]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, n_ in enumerate(PN):
    SECTIONS[f"p{k + 1}"] = {"description": n_, "start": FIRST[k]}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {s: i + 1 for i, s in enumerate(ORDER)}
SUBT = ["장바구니는 막고 API는 받아요", "입구, 규칙, 저장과 화살표의 방향", "0.2초 시험과 ESLint", "JSON 파일에서 카페 API로", "얻은 것, 낸 것, 그대로 둘 곳"]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for k, n_ in enumerate(PN):
    y = 200 + k * 140
    t.append(f'<div{rise(1)}{DELAY(k * 70)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:126px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
             + p(f"width:110px;flex:none;font-size:60px;font-weight:900;color:{[ERR, RUL, RUL, STO, COST][k]}", str(k + 1)) + p(f"width:620px;flex:none;font-size:40px;font-weight:700;color:{INK}", n_)
             + p(f"flex:1;white-space:nowrap;font-size:30px;color:{SUB}", SUBT[k]) + p(f"width:180px;flex:none;text-align:right;font-size:28px;color:{GRAY}", f"{page[FIRST[k]]}~{page[LAST[k]]}쪽") + '</div>')
t.append(p(f"position:absolute;left:96px;top:930px;font-size:30px;color:{SUB}", f"{page['trouble']}~{page['recap']}쪽은 막힐 때 보는 표와 한 장 정리예요"))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("한쪽 길에만 적은 규칙이 새는 장면에서 시작해서, 규칙을 한 파일로 모으고, 저장만 바꿔 보는 순서예요. 1파트에서 10잔 규칙이 장바구니에서만 지켜지는 것을 봐요. 2파트에서 입구, 규칙, 저장 세 칸으로 나눠요. 3파트에서는 규칙만 따로 시험하고, 규칙 파일이 바깥을 부르지 못하게 막아요. 4파트에서는 메뉴의 저장을 JSON 파일에서 1강의 카페 API로 바꿔요. 5파트에서는 나눠서 얻은 것과 낸 것, 그대로 두는 편이 나은 곳을 정해요. 4파트에는 1강의 카페 API가 8000번에서 켜져 있어야 해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-30T04:00:00Z"}, "lists": "js", "title": "화면, 규칙, 저장 나누기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
json.dump(deck, open(os.path.join(OUT, "deck.json"), "w"), ensure_ascii=False, indent=2)
print(len(ORDER), "slides", {k: v["start"] + " " + str(page[v["start"]]) for k, v in SECTIONS.items()})

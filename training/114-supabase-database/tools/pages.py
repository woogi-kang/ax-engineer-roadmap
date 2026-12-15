"""Writes every next-cafe state the deck (114) shows into tools/pages/NAME/ as the files the student types, with their
paths inside the project (app/..., components/..., data/..., lib/...). It also writes tools/pages/sql.json (the SQL the
student runs in the SQL Editor, step by step), tools/pages/scripts.json (the small supabase-js scripts the student runs
with `node --env-file=.env.local try.mjs`) and tools/pages/scenarios.json (what tools/run.js and tools/demo.js open).

Start (tools/start/ = the end of 99, copied from 99's tools/pages/route): data/menus.ts fetches the menus from the
Python server of 92 (localhost:8000), app/menu/page.tsx and app/menu/[id]/page.tsx use getMenus(), app/api/menus/route.ts
hands the menus that are not sold out to the kiosk page. 113 left `.env.local` with NEXT_PUBLIC_SUPABASE_URL and
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY; tools/run.js writes it from `npx supabase status -o env` of the local stack, so it
is not a state file. 114 moves the menus into a Supabase table and reads them with supabase-js on the Next server.

End state (tools/pages/final/, what 115 and 116 build on):
  lib/supabase/server.ts   createClient() with @supabase/ssr createServerClient and next/headers cookies()
  data/menus.ts            type Menu (sold_out), getMenus(keyword = "") with ilike, getMenu(id) with maybeSingle
  app/menu/page.tsx        reads ?q= from searchParams, a GET <form action="/menu"> with <input name="q">
  app/menu/[id]/page.tsx   getMenu(Number(id)), notFound(), next link with getMenu(id + 1)
  app/api/menus/route.ts   filter((m) => !m.sold_out)
  components/MenuSearch.tsx is gone (the search box moved to the server)."""
import subprocess
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
S = {}

BASE = {}
for root, _, fs_ in os.walk(START):
    for f in fs_:
        full = os.path.join(root, f)
        BASE[os.path.relpath(full, START)] = open(full).read()


def st(name, files, drop=()):
    f = dict(BASE)
    f.update(files)
    for d in drop:
        f.pop(d, None)
    S[name] = f
    return f


H1 = "text-4xl font-bold text-amber-900"
LIST = "mt-6 space-y-3"

# ---------- lib/supabase/server.ts: the @supabase/ssr pattern for the App Router ----------
SERVER = """import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

export async function createClient() {
  const cookieStore = await cookies();

  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        getAll() {
          return cookieStore.getAll();
        },
        setAll(cookiesToSet) {
          try {
            cookiesToSet.forEach(({ name, value, options }) =>
              cookieStore.set(name, value, options),
            );
          } catch {
            // Server Component에서는 쿠키를 바꿀 수 없어서 그냥 넘어가요.
          }
        },
      },
    },
  );
}
"""


def menu_page(body_top, imports, card_sold="m.sold_out", var="menus", props="", form=False):
    form_html = """      <form action="/menu" className="mt-6">
        <input
          name="q"
          defaultValue={q}
          placeholder="메뉴 이름으로 찾기"
          className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
      </form>
""" if form else ""
    return f"""{imports}
export default async function MenuPage({props}) {{
{body_top}  return (
    <main className="p-10">
      <h1 className="{H1}">메뉴</h1>
{form_html}      <div className="{LIST}">
        <Notice />
        {{{var}.map((m) => (
          <MenuCard key={{m.id}} id={{m.id}} name={{m.name}} price={{m.price}} soldOut={{{card_sold}}} />
        ))}}
      </div>
    </main>
  );
}}
"""


IMP_MIN = 'import MenuCard from "@/components/MenuCard";\nimport Notice from "@/components/Notice";\nimport { createClient } from "@/lib/supabase/server";\n'
IMP_GET = 'import MenuCard from "@/components/MenuCard";\nimport Notice from "@/components/Notice";\nimport { getMenus } from "@/data/menus";\n'

MIN_BODY = """  const supabase = await createClient();
  const { data: menus } = await supabase.from("menus").select();

"""
MIN_ERR_BODY = """  const supabase = await createClient();
  const { data: menus, error } = await supabase.from("menus").select();
  if (error) {
    throw new Error(error.message);
  }

"""

# ---------- data/menus.ts ----------
TYPE = """export type Menu = {
  id: number;
  name: string;
  price: number;
  sold_out: boolean;
};
"""
GET_MENUS = """export async function getMenus(): Promise<Menu[]> {
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("menus")
    .select("id, name, price, sold_out")
    .order("id");
  if (error) {
    throw new Error(`메뉴를 읽지 못했어요: ${error.message}`);
  }
  return data;
}
"""
GET_MENUS_Q = """export async function getMenus(keyword = ""): Promise<Menu[]> {
  const supabase = await createClient();
  let query = supabase.from("menus").select("id, name, price, sold_out");
  if (keyword) {
    query = query.ilike("name", `%${keyword}%`);
  }
  const { data, error } = await query.order("id");
  if (error) {
    throw new Error(`메뉴를 읽지 못했어요: ${error.message}`);
  }
  return data;
}
"""
GET_MENU = """export async function getMenu(id: number): Promise<Menu | null> {
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("menus")
    .select("id, name, price, sold_out")
    .eq("id", id)
    .maybeSingle();
  if (error) {
    throw new Error(`메뉴를 읽지 못했어요: ${error.message}`);
  }
  return data;
}
"""
IMP_DATA = 'import { createClient } from "@/lib/supabase/server";\n\n'
DATA_1 = IMP_DATA + TYPE + "\n" + GET_MENUS
DATA_2 = IMP_DATA + TYPE + "\n" + GET_MENUS + "\n" + GET_MENU
DATA_FINAL = IMP_DATA + TYPE + "\n" + GET_MENUS_Q + "\n" + GET_MENU

ROUTE_SOLD = BASE["app/api/menus/route.ts"].replace("!m.soldOut", "!m.sold_out")
DETAIL_FIND = BASE["app/menu/[id]/page.tsx"].replace("menu.soldOut", "menu.sold_out")
DETAIL = """import { notFound } from "next/navigation";
import Link from "next/link";
import { getMenu } from "@/data/menus";

export default async function MenuDetail({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const menu = await getMenu(Number(id));

  if (!menu) {
    notFound();
  }

  const next = await getMenu(menu.id + 1);

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">{menu.name}</h1>
      <p className="mt-2 text-2xl text-amber-700">{menu.price}원</p>
      {menu.sold_out && (
        <p className="mt-2 font-bold text-red-700">오늘은 품절이에요</p>
      )}
      <div className="mt-6 flex gap-6 text-amber-800 underline">
        <Link href="/menu">← 메뉴 목록</Link>
        {next && <Link href={`/menu/${next.id}`}>다음: {next.name} →</Link>}
      </div>
    </main>
  );
}
"""
SEARCH_PROPS = """{
  searchParams,
}: {
  searchParams: Promise<{ q?: string }>;
}"""
SEARCH_BODY = """  const { q = "" } = await searchParams;
  const menus = await getMenus(q);

"""

# 99's end (the Python server) and 113's .env.local
st("s99", {})
# Part 2: lib/supabase/server.ts, then the smallest page that reads the table
st("server", {"lib/supabase/server.ts": SERVER})
st("min", {"lib/supabase/server.ts": SERVER, "app/menu/page.tsx": menu_page(MIN_BODY, IMP_MIN)})
st("min_err", {"lib/supabase/server.ts": SERVER, "app/menu/page.tsx": menu_page(MIN_ERR_BODY, IMP_MIN)})
# Part 3: getMenus moves into data/menus.ts; the old soldOut name breaks three files, then the fix
st("getm", {"lib/supabase/server.ts": SERVER, "data/menus.ts": DATA_1,
            "app/menu/page.tsx": menu_page("  const menus = await getMenus();\n\n", IMP_GET, card_sold="m.soldOut")})
st("p3ok", {"lib/supabase/server.ts": SERVER, "data/menus.ts": DATA_1, "app/api/menus/route.ts": ROUTE_SOLD,
            "app/menu/[id]/page.tsx": DETAIL_FIND, "app/menu/page.tsx": menu_page("  const menus = await getMenus();\n\n", IMP_GET)})
# Part 5: a wrong table name, a wrong env name
st("e_table", dict(S["p3ok"], **{"data/menus.ts": DATA_1.replace('.from("menus")', '.from("menu")')}))
st("e_env", dict(S["p3ok"], **{"lib/supabase/server.ts": SERVER.replace("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "NEXT_PUBLIC_SUPABASE_KEY")}))
# Part 6: getMenu for the detail page, then the search box on the server (the end state)
st("detail", dict(S["p3ok"], **{"data/menus.ts": DATA_2, "app/menu/[id]/page.tsx": DETAIL}))
st("final", {"lib/supabase/server.ts": SERVER, "data/menus.ts": DATA_FINAL, "app/api/menus/route.ts": ROUTE_SOLD,
             "app/menu/[id]/page.tsx": DETAIL,
             "app/menu/page.tsx": menu_page(SEARCH_BODY, IMP_GET, props=SEARCH_PROPS, form=True)},
   drop=("components/MenuSearch.tsx",))

# ---------- SQL the student runs in the SQL Editor (run.js runs each step with psql as the postgres role) ----------
CREATE = """create table menus (
  id bigint generated always as identity primary key,
  name text not null,
  price integer not null,
  sold_out boolean not null default false,
  created_at timestamptz not null default now()
);"""
INSERT = """insert into menus (name, price, sold_out)
values
  ('아메리카노', 4500, false),
  ('라떼', 5000, true),
  ('모카', 5500, false),
  ('녹차', 4800, false);"""
SELECT = "select id, name, price, sold_out from menus order by id;"
RLS = "alter table menus enable row level security;"
POLICY = """create policy "누구나 메뉴를 읽어요"
on menus for select
to anon, authenticated
using (true);"""
SQL = {
    "reset": "drop table if exists menus;",
    "create": CREATE,
    "insert": INSERT,
    "select": SELECT,
    "where": "select name, price from menus where sold_out = false;",
    "order": "select name, price from menus order by price desc limit 2;",
    "ilike": "select name from menus where name ilike '%카%';",
    "rls": RLS,
    "policy": POLICY,
    "soldout_on": "update menus set sold_out = true where id = 3;",
    "soldout_off": "update menus set sold_out = false where id = 3;",
    "update_all": "update menus set sold_out = true;",
    "update_fix": "update menus set sold_out = (name = '라떼');",
    "delete_extra": "delete from menus where name = '바닐라라떼';",
    "policies": "select policyname, cmd, roles from pg_policies where tablename = 'menus';",
}

# ---------- supabase-js scripts (try.mjs in the project root, `node --env-file=.env.local try.mjs`) ----------
HEAD = """import { createClient } from "@supabase/supabase-js";

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL,
  process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY,
);

"""


def script(q, out="console.log(data, error);"):
    return HEAD + "const { data, error } = await supabase\n" + q + ";\n" + out + "\n"


SCRIPTS = {
    "select": script('  .from("menus")\n  .select("id, name, price, sold_out")\n  .order("id")'),
    "eq": script('  .from("menus")\n  .select("name, price")\n  .eq("sold_out", false)'),
    "order": script('  .from("menus")\n  .select("name, price")\n  .order("price", { ascending: false })\n  .limit(2)'),
    "ilike": script('  .from("menus")\n  .select("name")\n  .ilike("name", "%카%")'),
    "insert": script('  .from("menus")\n  .insert({ name: "바닐라라떼", price: 5800 })\n  .select()'),
    "update": script('  .from("menus")\n  .update({ sold_out: false })\n  .eq("id", 2)\n  .select()'),
    "delete": script('  .from("menus")\n  .delete()\n  .eq("id", 2)\n  .select()'),
    "update_all": script('  .from("menus")\n  .update({ sold_out: true })'),
    "wrong_col": script('  .from("menus")\n  .select("id, name, prize")'),
    "single": script('  .from("menus")\n  .select("id, name")\n  .eq("id", 99)\n  .maybeSingle()'),
}

# ---------- what tools/run.js does, in order ----------
# db: SQL steps (keys of SQL) run before the step; js: scripts run; state: the project files; get: pages curl-ed
RUN = [
    {"id": "db_create", "db": ["reset", "create", "insert", "select"]},
    {"id": "js_select_off", "js": ["select"]},
    {"id": "s99_off", "state": "s99", "get": ["/menu"]},
    {"id": "server", "state": "server"},
    {"id": "min", "state": "min", "get": ["/menu"], "shot": True},
    {"id": "min_err", "state": "min_err", "get": ["/menu"]},
    {"id": "js_filters", "db": ["where", "order", "ilike"], "js": ["eq", "order", "ilike", "single", "wrong_col"]},
    {"id": "getm", "state": "getm", "get": ["/menu"]},
    {"id": "p3ok", "state": "p3ok", "get": ["/menu", "/menu/3", "/api/menus"], "shot": True},
    {"id": "js_insert_off", "js": ["insert"], "db_after": ["select", "delete_extra"]},
    {"id": "rls_on", "db": ["rls"], "js": ["select", "insert", "update", "delete"], "state": "p3ok", "get": ["/menu"], "shot": True},
    {"id": "policy", "db": ["policy", "policies"], "js": ["select", "insert", "update", "update_all"], "state": "p3ok", "get": ["/menu"], "shot": True},
    {"id": "e_table", "state": "e_table", "get": ["/menu"], "shot": True},
    {"id": "e_env", "state": "e_env", "get": ["/menu"], "shot": True},
    {"id": "update_all", "db": ["update_all", "select"], "state": "p3ok", "get": ["/menu"], "db_after": ["update_fix", "select"], "shot": True},
    {"id": "soldout", "db": ["soldout_on", "select"], "state": "p3ok", "get": ["/menu"], "db_after": ["soldout_off"], "shot": True},
    {"id": "detail", "state": "detail", "get": ["/menu/3", "/menu/4", "/menu/99"], "shot": True},
    {"id": "final", "state": "final", "get": ["/menu", "/menu?q=%EC%B9%B4", "/menu?q=%EB%9D%BC", "/menu/2", "/menu/99", "/api/menus"], "shot": True},
]

# browser shots tools/demo.js takes (Chromium, 560 css px wide), keyed by the run step that leaves the page in place
SC = {
    "min": {"min": {"url": "/menu"}},
    "p3ok": {"p3ok": {"url": "/menu"}},
    "rls_on": {"rls_empty": {"url": "/menu"}},
    "policy": {"policy": {"url": "/menu"}},
    "e_table": {"e_table": {"url": "/menu", "wait": 3500}},
    "e_env": {"e_env": {"url": "/menu", "wait": 3500, "issue": True}},
    "update_all": {"update_all": {"url": "/menu"}},
    "soldout": {"soldout": {"url": "/menu"}},
    "detail": {"detail_3": {"url": "/menu/3"}, "detail_99": {"url": "/menu/99"}},
    "final": {"final": {"url": "/menu"}, "final_q": {"url": "/menu?q=카"}, "final_api": {"url": "/api/menus"}},
}

for name, files in S.items():
    for path, body in files.items():
        full = os.path.join(OUT, name, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w").write(body)
json.dump(SQL, open(os.path.join(OUT, "sql.json"), "w"), ensure_ascii=False, indent=1)
json.dump(SCRIPTS, open(os.path.join(OUT, "scripts.json"), "w"), ensure_ascii=False, indent=1)
json.dump({"run": RUN, "shots": SC}, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")

# save every .ts/.tsx the way VS Code's Prettier does, so tools/pages/<state>/ holds the exact files of each step
subprocess.run(["prettier", "--log-level", "warn", "--write"] + [os.path.join(dp, f) for dp, _, fs in os.walk(OUT) for f in fs if f.endswith((".ts", ".tsx"))], check=True)

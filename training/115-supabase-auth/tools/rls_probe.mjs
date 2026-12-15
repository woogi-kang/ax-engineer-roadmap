// 앱 밖에서 orders 표를 직접 찔러 보며 RLS가 막는 모습을 모아요.
// next-cafe 폴더에서 실행해요(supabase-js를 거기서 불러와요).
//   node --env-file=.env.local <이 파일> > rls.json
// a@example.com, b@example.com 은 로컬 스택에만 있는 예시 계정이에요.
import { createClient } from "@supabase/supabase-js";

const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
const out = {};

function client() {
  return createClient(url, key, { auth: { persistSession: false } });
}

const anon = client();
out.anon_select = await anon.from("orders").select("*");
out.anon_insert = await anon.from("orders").insert({ menu_id: 1, qty: 1 });

const a = client();
const signA = await a.auth.signInWithPassword({
  email: "a@example.com",
  password: "secret123",
});
const b = client();
const signB = await b.auth.signInWithPassword({
  email: "b@example.com",
  password: "secret456",
});
out.a_role = signA.data.user?.role;
out.a_select = await a.from("orders").select("id, user_id, menu_id, qty");
out.b_select = await b.from("orders").select("id, user_id, menu_id, qty");
out.a_insert_no_user_id = await a.from("orders").insert({ menu_id: 1, qty: 1 });
out.a_insert_as_b = await a
  .from("orders")
  .insert({ user_id: signB.data.user.id, menu_id: 1, qty: 1 });
out.a_update_b_row = await a
  .from("orders")
  .update({ qty: 99 })
  .eq("user_id", signB.data.user.id)
  .select();
out.a_delete_all = await a.from("orders").delete().neq("id", 0).select();

// 응답에서 강의에 필요한 칸만 남겨요.
const slim = {};
for (const [k, v] of Object.entries(out)) {
  slim[k] =
    v && typeof v === "object" && "status" in v
      ? { status: v.status, data: v.data, error: v.error }
      : v;
}
console.log(JSON.stringify(slim, null, 1));

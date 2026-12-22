import "server-only";
import { createClient } from "@/lib/supabase/server";

// 지금 로그인한 사람의 번호예요. 로그인하지 않았으면 undefined예요.
export async function getUserId() {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  return data?.claims?.sub;
}

// 번호가 있고, 그 번호가 ADMIN_USER_ID와 같을 때만 사장님이에요.
export function isAdmin(userId: string | undefined) {
  return Boolean(userId) && userId === process.env.ADMIN_USER_ID;
}

// 사장님이면 null, 아니면 거절하는 응답을 돌려줘요.
export async function denyUnlessAdmin() {
  const userId = await getUserId();
  if (isAdmin(userId)) return null;
  return userId
    ? Response.json({ error: "사장님만 할 수 있어요" }, { status: 403 })
    : Response.json({ error: "로그인해 주세요" }, { status: 401 });
}

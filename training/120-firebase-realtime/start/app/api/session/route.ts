import { cookies } from "next/headers";
import { adminAuth } from "@/lib/firebase/admin";
import { SESSION_COOKIE } from "@/lib/auth";

const FIVE_DAYS = 60 * 60 * 24 * 5;

// 브라우저가 보낸 ID 토큰을 세션 쿠키로 바꿔요
export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (typeof body?.idToken !== "string") {
    return Response.json({ error: "idToken이 없어요" }, { status: 400 });
  }
  try {
    const session = await adminAuth.createSessionCookie(body.idToken, {
      expiresIn: FIVE_DAYS * 1000,
    });
    (await cookies()).set(SESSION_COOKIE, session, {
      maxAge: FIVE_DAYS,
      httpOnly: true,
      secure: true,
      sameSite: "lax",
      path: "/",
    });
    return Response.json({ ok: true });
  } catch {
    return Response.json({ error: "로그인을 확인하지 못했어요" }, { status: 401 });
  }
}

export async function DELETE() {
  (await cookies()).delete(SESSION_COOKIE);
  return new Response(null, { status: 204 });
}

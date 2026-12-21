import "server-only";
import { cookies } from "next/headers";
import { adminAuth } from "@/lib/firebase/admin";

export const SESSION_COOKIE = "__session";

export type SessionUser = { uid: string; name: string; admin: boolean };

// 쿠키에 든 세션을 Firebase에 확인해요. 없거나 가짜면 null이에요.
export async function getUser(): Promise<SessionUser | null> {
  const value = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!value) {
    return null;
  }
  try {
    const decoded = await adminAuth.verifySessionCookie(value, true);
    return {
      uid: decoded.uid,
      name: decoded.name ?? decoded.email ?? "손님",
      // make-admin 스크립트로 붙인 표시예요
      admin: decoded.admin === true,
    };
  } catch {
    return null;
  }
}

// 관리자 작업 앞에서 한 번 더 확인해요
export async function requireAdmin(): Promise<SessionUser> {
  const user = await getUser();
  if (!user?.admin) {
    throw new Error("관리자만 할 수 있어요");
  }
  return user;
}

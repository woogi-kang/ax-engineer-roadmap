import "server-only";
import { cookies } from "next/headers";
import { adminAuth } from "@/lib/firebase/admin";

export const SESSION_COOKIE = "__session";

export type SessionUser = { uid: string; name: string };

// 쿠키에 든 세션을 Firebase에 확인해요. 없거나 가짜면 null이에요.
export async function getUser(): Promise<SessionUser | null> {
  const value = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!value) {
    return null;
  }
  try {
    const decoded = await adminAuth.verifySessionCookie(value, true);
    return { uid: decoded.uid, name: decoded.name ?? decoded.email ?? "손님" };
  } catch {
    return null;
  }
}

import { NextResponse, type NextRequest } from "next/server";
import { adminAuth } from "@/lib/firebase/admin";

// 로그인이 필요한 화면 앞에서 세션 쿠키를 확인해요
export async function proxy(request: NextRequest) {
  const session = request.cookies.get("__session")?.value;
  const user = session
    ? await adminAuth.verifySessionCookie(session, true).catch(() => null)
    : null;

  if (!user) {
    return NextResponse.redirect(new URL("/login", request.url));
  }
  // 가게 화면은 admin 표시가 있는 계정만 열어요
  if (request.nextUrl.pathname.startsWith("/store") && user.admin !== true) {
    return new NextResponse("가게 계정만 볼 수 있어요", { status: 403 });
  }
}

export const config = {
  matcher: ["/ticket", "/store"],
};

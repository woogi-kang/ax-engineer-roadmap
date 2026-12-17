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
  if (request.nextUrl.pathname.startsWith("/admin") && user.admin !== true) {
    return new NextResponse("관리자만 볼 수 있어요", { status: 403 });
  }
}

export const config = {
  matcher: ["/my-orders", "/admin/:path*"],
};

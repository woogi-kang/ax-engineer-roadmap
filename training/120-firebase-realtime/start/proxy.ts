import { NextResponse, type NextRequest } from "next/server";

// 세션 쿠키가 없으면 로그인 화면으로 보내요. 진짜인지는 서버에서 다시 확인해요.
export function proxy(request: NextRequest) {
  if (!request.cookies.has("__session")) {
    return NextResponse.redirect(new URL("/login", request.url));
  }
}

export const config = {
  matcher: ["/my-orders"],
};

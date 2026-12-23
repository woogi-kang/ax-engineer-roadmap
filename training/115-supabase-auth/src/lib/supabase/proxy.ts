import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";
import { isAdmin } from "@/lib/auth";

export async function updateSession(request: NextRequest) {
  let supabaseResponse = NextResponse.next({ request });

  const supabase = createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        getAll() {
          return request.cookies.getAll();
        },
        setAll(cookiesToSet, headers) {
          cookiesToSet.forEach(({ name, value }) =>
            request.cookies.set(name, value),
          );
          supabaseResponse = NextResponse.next({ request });
          cookiesToSet.forEach(({ name, value, options }) =>
            supabaseResponse.cookies.set(name, value, options),
          );
          Object.entries(headers).forEach(([key, value]) =>
            supabaseResponse.headers.set(key, value),
          );
        },
      },
    },
  );

  // createServerClient와 getClaims 사이에는 다른 코드를 넣지 않아요.
  const { data } = await supabase.auth.getClaims();
  const user = data?.claims;

  const path = request.nextUrl.pathname;
  const adminPage = path.startsWith("/admin") || path.startsWith("/orders");
  const blocked = adminPage
    ? !isAdmin(user?.sub)
    : !user && path.startsWith("/my-orders");
  if (blocked) {
    const url = request.nextUrl.clone();
    url.pathname = user ? "/my-orders" : "/login";
    const response = NextResponse.redirect(url);
    // 방금 새로 받은 토큰이 있으면 그 쿠키도 함께 보내요. 중간 서버가 담아 두지 않게 해요.
    supabaseResponse.cookies.getAll().forEach((c) => response.cookies.set(c));
    response.headers.set("cache-control", "private, no-store");
    return response;
  }

  return supabaseResponse;
}

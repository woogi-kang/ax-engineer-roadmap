import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { signOut } from "@/app/login/actions";

export default async function UserMenu() {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const email = data?.claims.email;

  if (!email) {
    return <Link href="/login">로그인</Link>;
  }

  return (
    <form action={signOut} className="flex gap-4">
      <span className="font-normal">{email}</span>
      <button>로그아웃</button>
    </form>
  );
}

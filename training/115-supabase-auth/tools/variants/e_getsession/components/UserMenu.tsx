import Link from "next/link";
import { signOut } from "@/app/login/actions";
import { createClient } from "@/lib/supabase/server";

export default async function UserMenu() {
  const supabase = await createClient();
  const { data } = await supabase.auth.getSession();
  const email = data.session?.user.email;

  if (!email) {
    return <Link href="/login">로그인</Link>;
  }

  return (
    <form action={signOut} className="flex items-center gap-4">
      <span className="font-normal">{email}</span>
      <button className="rounded-lg bg-white px-3 py-1 text-amber-900">
        로그아웃
      </button>
    </form>
  );
}

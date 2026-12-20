"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { onAuthStateChanged, signOut, type User } from "firebase/auth";
import { auth } from "@/lib/firebase/client";

export default function AuthNav() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => onAuthStateChanged(auth, setUser), []);

  async function logout() {
    await signOut(auth);
    await fetch("/api/session", { method: "DELETE" });
    router.push("/");
    router.refresh();
  }

  if (!user) {
    return <Link href="/login">로그인</Link>;
  }
  return (
    <button onClick={logout} className="underline">
      로그아웃
    </button>
  );
}

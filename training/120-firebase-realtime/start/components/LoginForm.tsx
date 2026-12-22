"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  createUserWithEmailAndPassword,
  GoogleAuthProvider,
  signInWithEmailAndPassword,
  signInWithPopup,
  type User,
} from "firebase/auth";
import { FirebaseError } from "firebase/app";
import { auth } from "@/lib/firebase/client";

const MESSAGES: Record<string, string> = {
  "auth/invalid-credential": "이메일이나 비밀번호가 맞지 않아요",
  "auth/email-already-in-use": "이미 가입한 이메일이에요",
  "auth/weak-password": "비밀번호는 6자 이상이어야 해요",
  "auth/invalid-email": "이메일 형식을 확인해 주세요",
};

export default function LoginForm() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  // 로그인이 끝나면 ID 토큰을 서버에 보내 세션 쿠키를 받아요
  async function finish(user: User) {
    const idToken = await user.getIdToken();
    const res = await fetch("/api/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ idToken }),
    });
    if (!res.ok) {
      throw new Error("세션을 만들지 못했어요");
    }
    router.push("/my-orders");
    router.refresh();
  }

  async function run(signIn: () => Promise<{ user: User }>) {
    setError("");
    try {
      const { user } = await signIn();
      await finish(user);
    } catch (e) {
      const code = e instanceof FirebaseError ? e.code : "";
      setError(MESSAGES[code] ?? (e as Error).message);
    }
  }

  return (
    <div className="mt-6 max-w-sm space-y-3">
      <input
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        placeholder="이메일"
        className="w-full rounded-lg border border-amber-300 px-4 py-2"
      />
      <input
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="비밀번호 (6자 이상)"
        className="w-full rounded-lg border border-amber-300 px-4 py-2"
      />
      <div className="flex gap-2">
        <button
          onClick={() => run(() => signInWithEmailAndPassword(auth, email, password))}
          className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        >
          로그인
        </button>
        <button
          onClick={() => run(() => createUserWithEmailAndPassword(auth, email, password))}
          className="rounded-lg border border-amber-700 px-4 py-2 font-bold text-amber-800"
        >
          가입하기
        </button>
      </div>
      <button
        onClick={() => run(() => signInWithPopup(auth, new GoogleAuthProvider()))}
        className="w-full rounded-lg border border-gray-300 px-4 py-2"
      >
        구글로 로그인
      </button>
      {error && <p className="text-red-700">{error}</p>}
    </div>
  );
}

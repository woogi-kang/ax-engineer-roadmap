"use client";

import { useActionState } from "react";
import { signIn, signUp } from "./actions";

export default function LoginPage() {
  const [inError, inAction, inPending] = useActionState(signIn, null);
  const [upError, upAction, upPending] = useActionState(signUp, null);

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">로그인</h1>
      <form className="mt-6 max-w-sm space-y-3">
        <input
          name="email"
          type="email"
          placeholder="이메일"
          className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <input
          name="password"
          type="password"
          placeholder="비밀번호"
          className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <div className="flex gap-3">
          <button
            formAction={inAction}
            disabled={inPending}
            className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
          >
            로그인
          </button>
          <button
            formAction={upAction}
            disabled={upPending}
            className="rounded-lg border border-amber-700 px-4 py-2 font-bold text-amber-800"
          >
            가입하기
          </button>
        </div>
        {(inError || upError) && (
          <p className="font-bold text-red-700">{inError || upError}</p>
        )}
      </form>
    </main>
  );
}

"use client";

import { useActionState } from "react";
import { signIn, signUp } from "@/app/login/actions";

export default function LoginForm() {
  const [upState, upAction, upPending] = useActionState(signUp, {
    message: "",
  });
  const [inState, inAction, inPending] = useActionState(signIn, {
    message: "",
  });
  const message = inState.message || upState.message;

  return (
    <form className="mt-6 flex max-w-sm flex-col gap-3">
      <input
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        name="email"
        type="email"
        placeholder="이메일"
        required
      />
      <input
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        name="password"
        type="password"
        placeholder="비밀번호 (6자 이상)"
        required
      />
      <div className="flex gap-3">
        <button
          className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
          formAction={inAction}
          disabled={inPending}
        >
          로그인
        </button>
        <button
          className="rounded-lg border border-amber-700 px-4 py-2 font-bold text-amber-800"
          formAction={upAction}
          disabled={upPending}
        >
          가입하기
        </button>
      </div>
      {message && <p className="font-bold text-red-700">{message}</p>}
    </form>
  );
}

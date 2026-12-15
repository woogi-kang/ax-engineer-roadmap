"use client";

import { useFormStatus } from "react-dom";

export default function SubmitButton() {
  const { pending } = useFormStatus();

  return (
    <button
      disabled={pending}
      className="h-fit rounded-lg bg-amber-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
    >
      {pending ? "추가하는 중..." : "메뉴 추가"}
    </button>
  );
}

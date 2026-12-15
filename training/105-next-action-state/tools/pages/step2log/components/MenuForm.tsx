"use client";

import { useActionState } from "react";
import { createMenu, type MenuFormState } from "@/app/admin/actions";

const initialState: MenuFormState = { message: "" };

export default function MenuForm() {
  const [state, formAction, pending] = useActionState(createMenu, initialState);

  return (
    <form action={formAction} className="mt-6 space-y-3">
      <div className="flex gap-3">
        <input
          name="name"
          placeholder="메뉴 이름"
          required
          className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <input
          name="price"
          type="number"
          placeholder="가격"
          required
          className="w-32 rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <button
          disabled={pending}
          className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        >
          메뉴 추가
        </button>
      </div>
      {state.message && (
        <p aria-live="polite" className="text-amber-900">
          {state.message}
        </p>
      )}
    </form>
  );
}

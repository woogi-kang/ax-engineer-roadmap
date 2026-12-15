"use client";

import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { createMenu, type MenuFormState } from "@/app/admin/actions";

const initialState: MenuFormState = { message: "" };

export default function MenuForm() {
  const [state, formAction] = useActionState(createMenu, initialState);
  const { pending } = useFormStatus();

  return (
    <form action={formAction} className="mt-6 space-y-3">
      <div className="flex gap-3">
        <div>
          <input
            name="name"
            placeholder="메뉴 이름"
            defaultValue={state.values?.name}
            className="rounded-lg border border-amber-300 bg-white px-4 py-2"
          />
          {state.errors?.name && (
            <p className="mt-1 text-sm text-red-700">{state.errors.name[0]}</p>
          )}
        </div>
        <div>
          <input
            name="price"
            placeholder="가격"
            defaultValue={state.values?.price}
            className="w-32 rounded-lg border border-amber-300 bg-white px-4 py-2"
          />
          {state.errors?.price && (
            <p className="mt-1 text-sm text-red-700">{state.errors.price[0]}</p>
          )}
        </div>
        <button disabled={pending}>{pending ? "추가하는 중..." : "메뉴 추가"}</button>
      </div>
      {state.message && (
        <p aria-live="polite" className="text-amber-900">
          {state.message}
        </p>
      )}
    </form>
  );
}

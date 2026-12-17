"use client";

import { useActionState } from "react";
import { createMenu, type MenuFormState } from "@/app/admin/actions";
import SubmitButton from "./SubmitButton";

const IMAGES = [
  { path: "/images/americano.jpg", label: "아메리카노 사진" },
  { path: "/images/latte.jpg", label: "라떼 사진" },
  { path: "/images/mocha.jpg", label: "모카 사진" },
  { path: "/images/greentea.jpg", label: "녹차 사진" },
  { path: "/images/new.jpg", label: "새 메뉴 사진" },
];

const initialState: MenuFormState = { message: "" };

export default function MenuForm() {
  const [state, formAction] = useActionState(createMenu, initialState);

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
        <div>
          <select
            name="image"
            defaultValue={state.values?.image ?? "/images/new.jpg"}
            className="rounded-lg border border-amber-300 bg-white px-4 py-2"
          >
            {IMAGES.map((img) => (
              <option key={img.path} value={img.path}>
                {img.label}
              </option>
            ))}
          </select>
          {state.errors?.image && (
            <p className="mt-1 text-sm text-red-700">{state.errors.image[0]}</p>
          )}
        </div>
        <SubmitButton />
      </div>
      {state.message && (
        <p aria-live="polite" className="text-amber-900">
          {state.message}
        </p>
      )}
    </form>
  );
}

"use client";

import { useActionState } from "react";
import { uploadPhoto } from "./actions";

export default function PhotoForm({ id }: { id: number }) {
  const [error, action, pending] = useActionState(uploadPhoto, null);

  return (
    <form action={action} className="flex items-center gap-3">
      <input type="hidden" name="id" value={id} />
      <input type="file" name="photo" accept="image/*" />
      <button
        disabled={pending}
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
      >
        올리기
      </button>
      {error && <p className="font-bold text-red-700">{error}</p>}
    </form>
  );
}

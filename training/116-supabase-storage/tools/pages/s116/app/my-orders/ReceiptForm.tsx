"use client";

import { useActionState } from "react";
import { uploadReceipt } from "./actions";

export default function ReceiptForm() {
  const [error, action, pending] = useActionState(uploadReceipt, null);

  return (
    <form action={action} className="mt-6 flex items-center gap-3">
      <input type="file" name="receipt" accept="image/*,application/pdf" />
      <button
        disabled={pending}
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
      >
        영수증 올리기
      </button>
      {error && <p className="font-bold text-red-700">{error}</p>}
    </form>
  );
}

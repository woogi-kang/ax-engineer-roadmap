"use client";

import { useOptimistic, useState, useTransition } from "react";
import { toggleClosed } from "@/app/actions";

type CloseButtonProps = {
  id: string;
  closed: boolean;
};

export default function CloseButton({ id, closed }: CloseButtonProps) {
  const [optimisticClosed, setOptimisticClosed] = useOptimistic(closed);
  const [isPending, startTransition] = useTransition();
  const [error, setError] = useState("");

  function toggle() {
    setError("");
    startTransition(async () => {
      setOptimisticClosed(!optimisticClosed);
      try {
        await toggleClosed(id);
      } catch {
        setError("서버에 저장하지 못해서 되돌렸어요");
      }
    });
  }

  return (
    <span className="flex items-center gap-2">
      <button
        onClick={toggle}
        className={`rounded-full px-3 py-1 text-sm font-bold ${
          optimisticClosed
            ? "bg-gray-200 text-gray-700"
            : "bg-green-100 text-green-800"
        }`}
      >
        {optimisticClosed ? "마감" : "모집 중"}
      </button>
      {isPending && <span className="text-sm text-gray-500">저장하는 중</span>}
      {error && <span className="text-sm text-red-700">{error}</span>}
    </span>
  );
}

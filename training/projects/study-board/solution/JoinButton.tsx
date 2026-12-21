"use client";

import { useState } from "react";

type JoinButtonProps = {
  capacity: number;
  joined: number;
  closed: boolean;
};

export default function JoinButton({
  capacity,
  joined,
  closed,
}: JoinButtonProps) {
  const [applied, setApplied] = useState(false);
  const count = joined + (applied ? 1 : 0);
  const full = count >= capacity;

  if (closed) {
    return <p className="font-bold text-gray-500">모집이 끝났어요</p>;
  }

  return (
    <div className="flex items-center gap-3">
      <button
        onClick={() => setApplied(!applied)}
        disabled={full && !applied}
        className="rounded-lg bg-indigo-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
      >
        {applied ? "신청 취소" : full ? "자리가 없어요" : "신청하기"}
      </button>
      <span className="text-indigo-900">
        {count} / {capacity}명
      </span>
    </div>
  );
}

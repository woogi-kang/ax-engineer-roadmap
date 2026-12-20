"use client";

import { useActionState, useEffect, useState } from "react";
import { collection, doc, onSnapshot, orderBy, query } from "firebase/firestore";
import { db } from "@/lib/firebase/client";
import { callNextTicket, type CallState } from "@/app/actions";

type BoardTicket = {
  number: number;
  partySize: number;
  status: "대기" | "호출";
};

const initialState: CallState = { message: "" };

export default function StoreBoard() {
  const [tickets, setTickets] = useState<BoardTicket[]>([]);
  const [calling, setCalling] = useState(0);
  const [error, setError] = useState("");
  const [state, formAction, pending] = useActionState(callNextTicket, initialState);

  useEffect(() => {
    const stopNow = onSnapshot(
      doc(db, "queue", "now"),
      (snap) => setCalling(snap.get("calling") ?? 0),
      (e) => setError(e.message),
    );
    // 모든 번호표를 번호 순서로 지켜봐요. 규칙이 admin 표시가 있는 사람에게만 허락해요
    const q = query(collection(db, "tickets"), orderBy("number"));
    const stopTickets = onSnapshot(
      q,
      (snap) => setTickets(snap.docs.map((d) => d.data() as BoardTicket)),
      (e) => setError(e.message),
    );
    return () => {
      stopNow();
      stopTickets();
    };
  }, []);

  if (error) {
    return <p className="mt-6 text-red-700">{error}</p>;
  }

  const waiting = tickets.filter((t) => t.status === "대기");

  return (
    <div className="mt-6 space-y-4">
      <p className="text-5xl font-bold">{calling}번</p>
      <form action={formAction}>
        <button
          disabled={pending}
          className="rounded-lg bg-blue-700 px-6 py-3 text-xl font-bold text-white disabled:bg-gray-400"
        >
          {pending ? "부르는 중..." : "다음 번호 부르기"}
        </button>
      </form>
      {state.message && <p>{state.message}</p>}

      <h2 className="text-xl font-bold">기다리는 손님 {waiting.length}팀</h2>
      <ul className="space-y-2">
        {waiting.map((t) => (
          <li key={t.number} className="rounded-lg border p-3">
            {t.number}번 · {t.partySize}명
          </li>
        ))}
      </ul>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useActionState, useEffect, useState } from "react";
import { onAuthStateChanged } from "firebase/auth";
import { collection, doc, onSnapshot, query, where } from "firebase/firestore";
import { auth, db } from "@/lib/firebase/client";
import { takeTicket, type TicketFormState } from "@/app/actions";

type MyTicketData = {
  number: number;
  partySize: number;
};

const initialState: TicketFormState = { message: "" };

export default function MyTicket() {
  const [tickets, setTickets] = useState<MyTicketData[] | null>(null);
  const [calling, setCalling] = useState(0);
  const [error, setError] = useState("");
  const [state, formAction, pending] = useActionState(takeTicket, initialState);

  useEffect(() => {
    // 지금 부르는 번호는 문서 하나라서 doc으로 지켜봐요
    const stopNow = onSnapshot(
      doc(db, "queue", "now"),
      (snap) => setCalling(snap.get("calling") ?? 0),
      (e) => setError(e.message),
    );

    let stopTickets = () => {};
    const stopAuth = onAuthStateChanged(auth, (user) => {
      stopTickets();
      if (!user) {
        setTickets([]);
        return;
      }
      // 규칙이 "내 번호표"만 허락하니까 쿼리에도 같은 조건을 넣어요
      const q = query(collection(db, "tickets"), where("userId", "==", user.uid));
      stopTickets = onSnapshot(
        q,
        (snap) => {
          const list = snap.docs.map((d) => d.data() as MyTicketData);
          setTickets(list.sort((a, b) => b.number - a.number));
        },
        (e) => setError(e.message),
      );
    });

    // 화면을 떠나면 세 구독을 모두 끊어요
    return () => {
      stopNow();
      stopTickets();
      stopAuth();
    };
  }, []);

  if (error) {
    return <p className="mt-6 text-red-700">{error}</p>;
  }
  if (!tickets) {
    return <p className="mt-6">번호표를 불러오는 중이에요</p>;
  }

  // 번호표와 지금 번호는 따로 지켜봐서 알림도 따로 와요. 그래서 status 대신 두 번호를 비교해요
  const mine = tickets[0];
  const ahead = mine ? mine.number - calling - 1 : 0;

  return (
    <div className="mt-6 space-y-4">
      <p className="text-xl">지금 부르는 번호: {calling}번</p>

      {mine && ahead >= 0 && (
        <p className="text-3xl font-bold">
          내 번호 {mine.number}번 · 앞에 {ahead}팀
        </p>
      )}
      {mine && ahead === -1 && (
        <p className="text-3xl font-bold text-green-800">
          {mine.number}번, 내 차례예요. 카운터로 와 주세요
        </p>
      )}

      {/* 기다리는 번호표가 없을 때만 새로 뽑아요 */}
      {(!mine || ahead < 0) && (
        <form action={formAction} className="flex items-center gap-2">
          <select name="partySize" defaultValue="2" className="rounded-lg border px-3 py-2">
            {[1, 2, 3, 4, 5, 6].map((n) => (
              <option key={n} value={n}>
                {n}명
              </option>
            ))}
          </select>
          <button
            disabled={pending}
            className="rounded-lg bg-blue-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
          >
            {pending ? "뽑는 중..." : "번호표 뽑기"}
          </button>
        </form>
      )}
      {state.message && <p>{state.message}</p>}
      {state.needLogin && (
        <Link href="/login" className="underline">
          로그인하러 가기
        </Link>
      )}
    </div>
  );
}

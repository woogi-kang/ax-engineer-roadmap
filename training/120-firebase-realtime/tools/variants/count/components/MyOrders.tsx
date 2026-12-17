"use client";

import { useEffect, useState } from "react";
import { onAuthStateChanged } from "firebase/auth";
import { collection, onSnapshot, query, where } from "firebase/firestore";
import { auth, db } from "@/lib/firebase/client";

type MyOrder = {
  id: number;
  total: number;
  status: string;
  items: { name: string; qty: number }[];
};

export default function MyOrders() {
  const [orders, setOrders] = useState<MyOrder[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let stopOrders = () => {};
    const stopAuth = onAuthStateChanged(auth, (user) => {
      stopOrders();
      if (!user) {
        setOrders([]);
        return;
      }
      // 보안 규칙이 "내 주문"만 허락하니까 쿼리에도 같은 조건을 넣어요
      const q = query(collection(db, "orders"), where("userId", "==", user.uid));
      // 주문 문서가 바뀔 때마다 이 함수가 다시 불려요
      stopOrders = onSnapshot(
        q,
        (snap) => {
          console.log("주문 알림", snap.size); // 몇 번 불리는지 세려고 잠깐 넣은 줄
          const list = snap.docs.map((d) => d.data() as MyOrder);
          setOrders(list.sort((a, b) => b.id - a.id));
        },
        (e) => setError(e.message),
      );
    });
    // 화면을 떠나면 두 구독을 모두 끊어요
    return () => {
      stopOrders();
      stopAuth();
    };
  }, []);

  if (error) {
    return <p className="mt-6 text-red-700">{error}</p>;
  }
  if (!orders) {
    return <p className="mt-6 text-amber-700">주문을 불러오는 중이에요</p>;
  }
  if (orders.length === 0) {
    return <p className="mt-6 text-amber-700">아직 주문이 없어요</p>;
  }
  return (
    <ul className="mt-6 space-y-3">
      {orders.map((o) => (
        <li key={o.id} className="rounded-xl border border-amber-200 bg-white p-4 text-lg text-amber-900">
          <span className="font-bold">{o.id}번</span>{" "}
          {o.items.map((i) => `${i.name} ${i.qty}잔`).join(", ")} · {o.total}원 ·{" "}
          <span className={o.status === "완료" ? "text-green-800" : "text-amber-700"}>
            {o.status}
          </span>
        </li>
      ))}
    </ul>
  );
}

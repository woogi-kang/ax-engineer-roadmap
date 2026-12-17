"use client";

import { useEffect, useState } from "react";
import { onAuthStateChanged } from "firebase/auth";
import { collection, getDocs } from "firebase/firestore";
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
    return onAuthStateChanged(auth, async (user) => {
      if (!user) {
        setOrders([]);
        return;
      }
      try {
        // 잘못된 예: 규칙이 알아서 내 주문만 골라 줄 거라 믿고 where를 뺐어요
        const snap = await getDocs(collection(db, "orders"));
        const list = snap.docs.map((d) => d.data() as MyOrder);
        setOrders(list.sort((a, b) => b.id - a.id));
      } catch (e) {
        console.error((e as { code?: string }).code, (e as Error).message);
        setError((e as Error).message);
      }
    });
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

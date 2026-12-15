"use client";

import { useEffect, useState } from "react";
import type { Order } from "@/data/orders";

export default function OrderCount() {
  const [orders, setOrders] = useState<Order[]>([]);

  useEffect(() => {
    async function loadOrders() {
      const res = await fetch("/api/orders");
      setOrders(await res.json());
    }
    loadOrders();
    const timer = setInterval(loadOrders, 5000);
    return () => clearInterval(timer);
  }, []);

  return <p className="mt-2 text-lg text-gray-600">주문 {orders.length}건</p>;
}

import { useState } from "react";

function OrderLog() {
  const [orders, setOrders] = useState<string[]>([]);

  function addLatte() {
    orders.push("라떼");
    setOrders(orders);
    console.log("orders:", orders);
  }

  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <button className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white" onClick={addLatte}>
        라떼 담기
      </button>
      <p className="mt-4 text-lg text-amber-900">주문: {orders.join(", ")}</p>
      <p className="mt-2 text-amber-700">모두 {orders.length}잔</p>
    </div>
  );
}

export default OrderLog;

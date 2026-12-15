import { useState } from "react";

export default function Home() {
  const [qty, setQty] = useState(0);

  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <h1 className="text-center text-4xl font-bold text-amber-900">
        우리 카페 메뉴
      </h1>
      <button onClick={() => setQty(qty + 1)}>담기 {qty}잔</button>
    </main>
  );
}

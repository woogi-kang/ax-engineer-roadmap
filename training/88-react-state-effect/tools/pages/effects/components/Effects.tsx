import { useEffect, useState } from "react";

function Effects() {
  const [qty, setQty] = useState(0);
  const [ice, setIce] = useState(false);

  useEffect(() => {
    console.log("A: 그릴 때마다");
  });

  useEffect(() => {
    console.log("B: 처음 한 번");
  }, []);

  useEffect(() => {
    console.log("C: qty가 바뀔 때", qty);
  }, [qty]);

  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <p className="text-2xl font-bold text-amber-900">
        라떼 {qty}잔 · 얼음 {ice ? "많이" : "보통"}
      </p>
      <div className="mt-4">
        <button className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white" onClick={() => setQty(qty + 1)}>
          +
        </button>
        <button className="ml-4 rounded-lg bg-amber-700 px-4 py-2 font-bold text-white" onClick={() => setIce(!ice)}>
          얼음
        </button>
      </div>
    </div>
  );
}

export default Effects;

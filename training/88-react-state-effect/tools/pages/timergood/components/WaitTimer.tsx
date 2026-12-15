import { useEffect, useState } from "react";

function WaitTimer() {
  const [sec, setSec] = useState(0);

  useEffect(() => {
    const id = setInterval(() => {
      setSec((prev) => prev + 1);
    }, 1000);

    return () => {
      clearInterval(id);
    };
  }, []);

  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <p className="text-lg text-amber-700">주문한 지</p>
      <p className="mt-2 text-4xl font-bold text-amber-900">{sec}초</p>
    </div>
  );
}

export default WaitTimer;

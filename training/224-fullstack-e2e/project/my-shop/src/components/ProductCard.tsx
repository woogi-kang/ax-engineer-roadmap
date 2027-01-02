import { useState } from "react";
import { authHeader } from "../token";

type ProductCardProps = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  onAdd: (id: number) => void;
};

function ProductCard({ id, name, price, soldOut, onAdd }: ProductCardProps) {
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleOrder() {
    setMessage(null);
    setError(null);
    try {
      const res = await fetch("/api/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json", ...authHeader() },
        body: JSON.stringify({ productId: id, qty: 1 }),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(res.status === 401 ? "로그인하고 주문해 주세요" : data.detail);
        return;
      }
      setMessage(`${data.id}번 주문을 받았어요`);
      onAdd(id);
    } catch (err) {
      console.error(err);
      setError("주문을 보내지 못했어요");
    }
  }

  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <h2 className="text-2xl font-bold text-amber-900">
        {name}
        {soldOut && (
          <span className="ml-2 rounded-full bg-red-100 px-3 py-1 text-sm font-bold text-red-700">
            품절
          </span>
        )}
      </h2>
      <p className="mt-2 text-lg text-amber-700">{price}원</p>
      {soldOut ? (
        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>
      ) : (
        <button
          className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white"
          onClick={handleOrder}
        >
          주문
        </button>
      )}
      {message && <p className="mt-3 font-bold text-green-700">{message}</p>}
      {error && (
        <p className="mt-3 rounded-xl bg-red-50 p-3 font-bold text-red-700">
          {error}
        </p>
      )}
    </div>
  );
}

export default ProductCard;

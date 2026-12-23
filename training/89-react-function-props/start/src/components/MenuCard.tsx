import { useState } from "react";

type MenuCardProps = {
  name: string;
  price: number;
  soldOut: boolean;
};

function MenuCard({ name, price, soldOut }: MenuCardProps) {
  const [qty, setQty] = useState(0);

  function minus() {
    if (qty > 0) {
      setQty(qty - 1);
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
        <div className="mt-4">
          <button
            className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
            onClick={() => minus()}
          >
            −
          </button>
          <span className="mx-4 text-xl font-bold text-amber-900">{qty}잔</span>
          <button
            className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
            onClick={() => setQty(qty + 1)}
          >
            +
          </button>
        </div>
      )}
    </div>
  );
}

export default MenuCard;

import Link from "next/link";
import QtyButton from "./QtyButton";

type ProductCardProps = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export default function ProductCard({ id, name, price, soldOut }: ProductCardProps) {
  return (
    <div className="rounded-xl border border-amber-200 bg-white p-4">
      <h2 className="text-2xl font-bold text-amber-900">
        <Link href={`/products/${id}`}>{name}</Link>
        {soldOut && (
          <span className="ml-2 rounded-full bg-red-100 px-3 py-1 text-sm text-red-700">
            품절
          </span>
        )}
      </h2>
      <p className="mt-2 text-lg text-amber-700">{price}원</p>
      {soldOut ? (
        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>
      ) : (
        <QtyButton price={price} />
      )}
    </div>
  );
}

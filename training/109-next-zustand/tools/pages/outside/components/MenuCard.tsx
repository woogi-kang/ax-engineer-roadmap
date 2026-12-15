import Image from "next/image";
import Link from "next/link";
import QtyButton from "./QtyButton";

type MenuCardProps = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

export default function MenuCard({
  id,
  name,
  price,
  soldOut,
  image,
}: MenuCardProps) {
  return (
    <div className="rounded-xl border border-amber-200 bg-white p-4">
      <Image
        src={image}
        alt={name}
        width={448}
        height={336}
        className="mb-3 rounded-lg"
      />
      <h2 className="text-2xl font-bold text-amber-900">
        <Link href={`/menu/${id}`}>{name}</Link>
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
        <QtyButton id={id} name={name} price={price} />
      )}
    </div>
  );
}

type ProductCardProps = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  onAdd: (id: number) => void;
};

function ProductCard({ id, name, price, soldOut, onAdd }: ProductCardProps) {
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
          onClick={() => onAdd(id)}
        >
          담기
        </button>
      )}
    </div>
  );
}

export default ProductCard;

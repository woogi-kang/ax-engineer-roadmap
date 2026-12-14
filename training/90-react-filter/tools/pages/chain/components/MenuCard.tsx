type MenuCardProps = {
  name: string;
  price: number;
  soldOut: boolean;
};

function MenuCard({ name, price, soldOut }: MenuCardProps) {
  return (
    <div className="mx-auto mt-3 max-w-sm rounded-2xl border border-amber-200 bg-white px-5 py-3 shadow-md">
      <h2 className="text-xl font-bold text-amber-900">
        {name}
        {soldOut && <span className="ml-2 rounded-full bg-red-100 px-3 py-1 text-sm font-bold text-red-700">품절</span>}
      </h2>
      <p className="mt-1 text-amber-700">{price}원</p>
    </div>
  );
}

export default MenuCard;

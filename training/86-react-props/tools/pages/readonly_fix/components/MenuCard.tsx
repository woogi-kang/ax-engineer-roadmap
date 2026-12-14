import OrderButton from "./OrderButton";

type MenuCardProps = {
  name: string;
  price: number;
};

function MenuCard({ name, price }: MenuCardProps) {
  const salePrice = price - 500;
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <h2 className="text-2xl font-bold text-amber-900">{name}</h2>
      <p className="mt-2 text-lg text-amber-700">{salePrice}원</p>
      <OrderButton />
    </div>
  );
}

export default MenuCard;

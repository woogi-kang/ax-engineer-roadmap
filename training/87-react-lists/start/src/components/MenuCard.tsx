import OrderButton from "./OrderButton";

type MenuCardProps = {
  name: string;
  price: number;
  size?: string;
};

function MenuCard({ name, price, size = "M" }: MenuCardProps) {
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <h2 className="text-2xl font-bold text-amber-900">{name}</h2>
      <p className="mt-2 text-lg text-amber-700">{price}원</p>
      <p className="mt-1 text-sm text-amber-600">{size} 사이즈</p>
      <OrderButton />
    </div>
  );
}

export default MenuCard;

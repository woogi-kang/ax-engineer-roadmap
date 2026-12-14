import OrderButton from "./OrderButton";

type MenuCardProps = {
  name: string;
  price: number;
  buttonText?: string;
};

function MenuCard({ name, price, buttonText = "담기" }: MenuCardProps) {
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <h2 className="text-2xl font-bold text-amber-900">{name}</h2>
      <p className="mt-2 text-lg text-amber-700">{price}원</p>
      <OrderButton text={buttonText} />
    </div>
  );
}

export default MenuCard;

type OrderButtonProps = {
  text: string;
};

function OrderButton({ text }: OrderButtonProps) {
  return <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">{text}</button>;
}

export default OrderButton;

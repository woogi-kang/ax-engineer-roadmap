export type CartItem = {
  id: number;
  name: string;
  price: number;
  qty: number;
};

type CartProps = {
  items: CartItem[];
  onRemove: (id: number) => void;
  onClear: () => void;
};

function Cart({ items, onRemove, onClear }: CartProps) {
  const total = items.reduce((sum, c) => sum + c.price * c.qty, 0);

  return (
    <section className="mx-auto mt-6 max-w-sm rounded-2xl bg-white p-6 shadow-md">
      <h2 className="text-2xl font-bold text-amber-900">장바구니</h2>
      {items.length === 0 && (
        <p className="mt-2 text-amber-700">아직 담은 메뉴가 없어요</p>
      )}
      <ul>
        {items.map((c) => (
          <li key={c.id} className="mt-3 text-lg">
            {c.name} × {c.qty} · {c.price * c.qty}원
            <button
              className="ml-3 rounded-full bg-amber-200 px-3 py-1 text-sm font-bold text-amber-900"
              onClick={() => onRemove(c.id)}
            >
              빼기
            </button>
          </li>
        ))}
      </ul>
      <p className="mt-4 text-xl font-bold text-amber-900">합계 {total}원</p>
      <button
        className="mt-4 rounded-full bg-amber-900 px-5 py-2 font-bold text-white"
        onClick={onClear}
      >
        비우기
      </button>
    </section>
  );
}

export default Cart;

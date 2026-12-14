type CartItem = { name: string; price: number; qty: number };

const cart: CartItem[] = [
  { name: "아메리카노", price: 4500, qty: 2 },
  { name: "라떼", price: 5000, qty: 1 },
];

function cartTotal(items: CartItem[]): number {
  return items.reduce((sum, item) => sum + item.price * item.qty, 0);
}

cart.push({ name: "모카", price: 5500, qty: "1" });
console.log(`합계 ${cartTotal(cart)}원`);

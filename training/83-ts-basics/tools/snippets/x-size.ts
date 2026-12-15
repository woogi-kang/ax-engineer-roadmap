type Size = "S" | "M" | "L";
type Order = { menu: string; price: number; size: Size };

function finalPrice(order: Order): number {
  switch (order.size) {
    case "S":
      return order.price - 500;
    case "M":
      return order.price;
    case "L":
      return order.price + 500;
  }
}

const orders: Order[] = [
  { menu: "라떼", price: 5000, size: "S" },
  { menu: "모카", price: 5500, size: "L" },
  { menu: "녹차", price: 4800, size: "Large" },
];

for (const o of orders) {
  console.log(`${o.menu} ${o.size} ${finalPrice(o)}원`);
}

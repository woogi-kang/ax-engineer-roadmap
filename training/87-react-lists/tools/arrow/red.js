const menus = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
];

const total = menus.reduce((sum, m) => sum + m.price, 0);
console.log(total);

const open = menus.reduce((sum, m) => {
  if (m.soldOut) {
    return sum;
  }
  return sum + m.price;
}, 0);
console.log(open);

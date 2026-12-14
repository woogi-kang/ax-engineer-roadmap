type Menu = {
  name: string;
  price: number;
  soldOut: boolean;
};

const latte: Menu = { name: "라떼", price: 5000, soldOut: true };
const menus: Menu[] = [
  latte,
  { name: "모카", price: 5500, soldOut: false },
  { name: "녹차", price: 4800, soldout: false },
];
console.log(menus.length);

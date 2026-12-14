type Menu = { name: string; price: number; soldOut: boolean };

const menus: Menu[] = [
  { name: "아메리카노", price: 4500, soldOut: false },
  { name: "라떼", price: 5000, soldOut: true },
  { name: "모카", price: 5500, soldOut: false },
];

const openMenus = menus.filter((m) => !m.soldOut);
const menuNames = openMenus.map((m) => m.name);
const sum = openMenus.reduce((acc, m) => acc + m.price, 0);
const addTip = (price: number, tip: number) => price + tip;

console.log(menuNames);
console.log(addTip(sum, 1000));

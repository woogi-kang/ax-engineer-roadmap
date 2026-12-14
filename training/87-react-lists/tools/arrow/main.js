const menus = [
  { id: 1, name: "아메리카노", price: 4500 },
  { id: 2, name: "라떼", price: 5000 },
  { id: 3, name: "모카", price: 5500 },
];

const a = menus.map((m) => m.name);
const b = menus.map((m) => {
  return m.name;
});
const c = menus.map((m) => {
  m.name;
});
console.log(a);
console.log(b);
console.log(c);

const menus = [
  { id: 1, name: "아메리카노", price: 4500 },
  { id: 2, name: "라떼", price: 5000 },
];

const x = menus.map((m) => {
  name: m.name;
});
const y = menus.map((m) => ({ name: m.name }));
console.log(x);
console.log(y);

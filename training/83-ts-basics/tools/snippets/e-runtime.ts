type Order = { menu: string; qty: number };

const text = '{ "menu": "라떼", "qty": "2" }';
const order: Order = JSON.parse(text);

console.log(order.qty + 1);
console.log(Number(order.qty) + 1);

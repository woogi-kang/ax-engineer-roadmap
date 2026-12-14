function total(price: number, qty: number) {
  return price * qty;
}
console.log(total(4500));

function total2(price: number, qty = 1) {
  return price * qty;
}
console.log(total2(4500));
console.log(total2(4500, "2"));

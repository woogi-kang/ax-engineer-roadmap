function total(price: number, qty: number): number {
  return price * qty;
}

function label(price: number): string {
  return price;
}

const sum = total(4500, 2);
console.log(sum, label(sum));

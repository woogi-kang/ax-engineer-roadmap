interface Menu {
  name: string;
  price: number;
  soldOut: boolean;
}

const latte: Menu = { name: "라떼", price: 5000, soldOut: true };
console.log(latte.name);

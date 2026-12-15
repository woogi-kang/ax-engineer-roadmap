type Menu = { name: string; price: number; soldOut: boolean; tag?: string };

const menus: Menu[] = [
  { name: "아메리카노", price: 4500, soldOut: false, tag: "인기" },
  { name: "라떼", price: 5000, soldOut: true },
  { name: "모카", price: 5500, soldOut: false },
];

function cardText(m: Menu): string {
  const state = m.soldOut ? "품절" : `${m.price}원`;
  return `[${m.tag ?? "기본"}] ${m.name} · ${state}`;
}

for (const m of menus) {
  console.log(cardText(m));
}

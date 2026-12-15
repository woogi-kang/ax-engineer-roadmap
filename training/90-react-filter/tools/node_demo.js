// Runs the small filter samples of the deck (90) with real Node.js and saves code + output to out/node.json.
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const MENUS = `const menus = [
  { name: "아메리카노", price: 4500, soldOut: false },
  { name: "라떼", price: 5000, soldOut: true },
  { name: "모카", price: 5500, soldOut: false },
  { name: "녹차", price: 4800, soldOut: false },
];
`;
const S = {
  table: MENUS + `
const flags = menus.map((m) => m.price <= 5000);
console.log(flags);
const cheap = menus.filter((m) => m.price <= 5000);
console.log(cheap.map((m) => m.name));
console.log(menus.length);
`,
  prices: `const prices = [4500, 5000, 5500, 4800];
const cheap = prices.filter((p) => p <= 5000);
console.log(cheap);
console.log(prices);
`,
  empty: `console.log("라떼".includes("라"));
console.log("라떼".includes(""));
console.log("라떼".includes("라 "));
console.log("라떼".includes("라 ".trim()));
console.log("Latte".includes("latte"));
console.log("Latte".toLowerCase().includes("latte"));
`,
  noreturn: MENUS + `
const a = menus.filter((m) => { m.price <= 5000; });
const b = menus.filter((m) => { return m.price <= 5000; });
console.log(a.length, b.length);
`,
  twoWays: MENUS + `
const one = menus.filter((m) => m.price <= 5000 && !m.soldOut);
const two = menus.filter((m) => m.price <= 5000).filter((m) => !m.soldOut);
console.log(one.map((m) => m.name));
console.log(two.map((m) => m.name));
`,
  truth: `const menus = [
  { name: "아메리카노", soldOut: false, category: "커피" },
  { name: "라떼", soldOut: true, category: "커피" },
  { name: "모카", soldOut: false, category: "커피" },
  { name: "녹차", soldOut: false, category: "차" },
  { name: "유자차", soldOut: false, category: "차" },
  { name: "치즈케이크", soldOut: false, category: "디저트" },
  { name: "마들렌", soldOut: true, category: "디저트" },
  { name: "쿠키", soldOut: false, category: "디저트" },
];
const keyword = "";
const category = "커피";
const hideSold = true;

for (const m of menus) {
  const matchName = m.name.includes(keyword.trim());
  const matchCategory = category === "전체" || m.category === category;
  const matchSold = !hideSold || !m.soldOut;
  console.log(m.name, matchName, matchCategory, matchSold);
}
`,
};
const out = {};
const OUTD = path.join(__dirname, 'out');
fs.mkdirSync(OUTD, { recursive: true });
for (const [k, code] of Object.entries(S)) {
  fs.writeFileSync('/tmp/_s.js', code);
  out[k] = { code, out: execFileSync('node', ['/tmp/_s.js']).toString() };
}
out.node = process.version;
fs.writeFileSync(path.join(OUTD, 'node.json'), JSON.stringify(out, null, 1));
for (const k of Object.keys(S)) console.log('--', k, '\n' + out[k].out);

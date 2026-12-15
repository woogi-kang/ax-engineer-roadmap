type Order = {
  menu: string;
  qty: number;
  memo?: string;
};

const a: Order = { menu: "라떼", qty: 1 };
const b: Order = { menu: "모카", qty: 2, memo: "샷 추가" };

console.log(a.memo.length);
console.log(a.memo ?? "요청 없음");
console.log(b.memo ?? "요청 없음");

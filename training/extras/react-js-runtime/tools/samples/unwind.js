function makeCoffee() {
  throw new Error("원두가 없어요");
}
function order() {
  makeCoffee();
  console.log("주문 완료");
}
try {
  order();
} catch (error) {
  console.log("잡았어요:", error.message);
}
console.log("다음 손님");

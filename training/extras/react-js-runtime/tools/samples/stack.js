function makeCoffee() {
  throw new Error("원두가 없어요");
}
function order() {
  makeCoffee();
}
order();

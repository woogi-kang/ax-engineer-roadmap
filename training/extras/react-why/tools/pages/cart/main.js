const cart = [];
const badge = document.querySelector("#badge");
const list = document.querySelector("#list");
const total = document.querySelector("#total");

function sum() {
  return cart.reduce((s, m) => s + m.price, 0);
}

function add(menu) {
  cart.push(menu);
  badge.textContent = `${cart.length}잔`;
  const li = document.createElement("li");
  li.textContent = `${menu.name} ${menu.price}원`;
  list.append(li);
  total.textContent = `합계 ${sum()}원`;
}

function removeLast() {
  cart.pop();
  badge.textContent = `${cart.length}잔`;
  list.lastElementChild.remove();
  // 합계 고치기를 빠뜨렸어요
}

for (const btn of document.querySelectorAll(".menus button")) {
  btn.addEventListener("click", () => {
    add({ name: btn.dataset.name, price: Number(btn.dataset.price) });
  });
}
document.querySelector("#remove").addEventListener("click", removeLast);

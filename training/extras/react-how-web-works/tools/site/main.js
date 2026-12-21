const button = document.querySelector("button");
const count = document.querySelector("#count");

button.addEventListener("click", () => {
  count.textContent = Number(count.textContent) + 1;
});

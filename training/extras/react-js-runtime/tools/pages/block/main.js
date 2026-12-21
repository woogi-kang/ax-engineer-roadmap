const count = document.querySelector("#count");
let n = 0;

document.querySelector("#heavy").addEventListener("click", () => {
  const start = Date.now();
  while (Date.now() - start < 2000) {}
  console.log("계산 끝", Math.round(performance.now()));
});

document.querySelector("#plus").addEventListener("click", (event) => {
  n++;
  count.textContent = n;
  console.log(
    "누른 때",
    Math.round(event.timeStamp),
    "처리한 때",
    Math.round(performance.now()),
  );
});

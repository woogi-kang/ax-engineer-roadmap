// 타자 네 번(100ms 간격)을 흉내 내고, 바로 바꿀 때와 300ms 기다릴 때를 비교해요
const typed = ["ㅇ", "아", "암", "아메"];
const start = Date.now();
const ms = () => String(Date.now() - start).padStart(4) + "ms";

console.log("바로 바꾸기");
for (const [i, v] of typed.entries()) {
  setTimeout(() => console.log(ms(), "replace /menu?q=" + v), i * 100);
}

let timer;
setTimeout(() => {
  console.log("300ms 기다렸다 바꾸기");
  const base = Date.now();
  for (const [i, v] of typed.entries()) {
    setTimeout(() => {
      clearTimeout(timer);
      timer = setTimeout(
        () => console.log(String(Date.now() - base).padStart(4) + "ms", "replace /menu?q=" + v),
        300,
      );
    }, i * 100);
  }
}, 600);

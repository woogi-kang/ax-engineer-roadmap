const start = Date.now();
setTimeout(() => console.log("100ms 타이머:", Date.now() - start, "ms"), 100);

async function heavy() {
  while (Date.now() - start < 2000) {}
  return "계산 끝";
}

heavy().then((text) => console.log(text, Date.now() - start, "ms"));
console.log("heavy 밖:", Date.now() - start, "ms");

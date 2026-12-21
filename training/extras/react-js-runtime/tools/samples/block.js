const start = Date.now();
setTimeout(() => {
  console.log("타이머:", Date.now() - start, "ms");
}, 100);
while (Date.now() - start < 3000) {}
console.log("반복 끝:", Date.now() - start, "ms");

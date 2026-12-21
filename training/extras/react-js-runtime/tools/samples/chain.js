setTimeout(() => console.log("타이머"), 0);
Promise.resolve()
  .then(() => console.log("then 1"))
  .then(() => console.log("then 2"))
  .then(() => console.log("then 3"));
console.log("동기 끝");

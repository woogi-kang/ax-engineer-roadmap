const p = new Promise((resolve) => {
  setTimeout(() => resolve("라떼 완성"), 1000);
});
p.then((value) => console.log("then:", value));
console.log(p);
setTimeout(() => console.log(p), 1500);

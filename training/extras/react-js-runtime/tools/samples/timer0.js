const start = Date.now();
setTimeout(() => console.log("0ms 타이머:", Date.now() - start, "ms"), 0);
setTimeout(() => console.log("500ms 타이머:", Date.now() - start, "ms"), 500);
console.log("맡기고 바로:", Date.now() - start, "ms");

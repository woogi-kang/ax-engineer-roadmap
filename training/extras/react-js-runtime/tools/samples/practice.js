async function brew() {
  console.log("B1");
  await Promise.resolve();
  console.log("B2");
}

setTimeout(() => console.log("T"), 0);
brew();
Promise.resolve().then(() => console.log("P"));
console.log("S");

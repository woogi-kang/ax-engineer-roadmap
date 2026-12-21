const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function load() {
  console.log("2. load 시작");
  await wait(1000);
  console.log("4. await 다음");
}

console.log("1. 시작");
load();
console.log("3. load 밖");

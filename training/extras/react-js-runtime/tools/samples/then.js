const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function load() {
  console.log("2. load 시작");
  return wait(1000).then(() => {
    console.log("4. await 다음");
  });
}

console.log("1. 시작");
load();
console.log("3. load 밖");

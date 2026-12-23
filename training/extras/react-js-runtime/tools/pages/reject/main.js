const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function loadMenus() {
  await wait(500);
  throw new Error("서버 응답 500");
}

try {
  loadMenus();
  console.log("1. try 끝");
} catch (error) {
  console.log("잡았어요:", error.message);
}
console.log("2. 다음 줄");

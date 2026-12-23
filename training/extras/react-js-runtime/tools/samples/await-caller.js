const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function loadMenus() {
  await wait(500);
  throw new Error("서버 응답 500");
}

async function start() {
  try {
    await loadMenus();
  } catch (error) {
    console.log("잡았어요:", error.message);
  }
}

start();
console.log("1. 다음 줄");

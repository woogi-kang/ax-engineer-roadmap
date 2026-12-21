const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function loadMenus() {
  try {
    await wait(500);
    throw new Error("서버 응답 500");
  } catch (error) {
    console.log("잡았어요:", error.message);
  }
}

loadMenus();
console.log("1. 다음 줄");

// Screens of my-cafe for the deck: tools/out/*.png. Usage: APP=~/my-cafe node tools/shots.js
// Runs `vite` in a copy of the app whose reset() lost the category line (the scene of the first slide),
// and answers /api/menus.json with the menus of React 13강. NODE_PATH must have playwright.
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const fs = require("fs"),
  os = require("os"),
  path = require("path");
const app = (process.env.APP || "~/my-cafe").replace("~", os.homedir());
const lesson = path.join(__dirname, "..");
const d = fs.mkdtempSync(path.join(os.tmpdir(), "cafe-"));
for (const f of [
  "package.json",
  "index.html",
  "tsconfig.json",
  "tsconfig.app.json",
  "tsconfig.node.json",
])
  fs.copyFileSync(path.join(app, f), path.join(d, f));
fs.symlinkSync(
  path.join(fs.realpathSync(app), "node_modules"),
  path.join(d, "node_modules"),
);
fs.cpSync(path.join(lesson, "start"), d, { recursive: true });
fs.copyFileSync(
  path.join(app, "src", "main.tsx"),
  path.join(d, "src", "main.tsx"),
);
const list = path.join(d, "src/components/MenuList.tsx"),
  good = fs.readFileSync(list, "utf8");
const bad = good.replace(
  '    setCategory("전체");\n    setHideSold',
  "    setHideSold",
);
if (bad === good) throw new Error("reset() changed");
fs.writeFileSync(list, bad);
const menus = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false, category: "커피" },
  { id: 2, name: "라떼", price: 5000, soldOut: true, category: "커피" },
  { id: 3, name: "모카", price: 5500, soldOut: false, category: "커피" },
  { id: 4, name: "녹차", price: 4800, soldOut: false, category: "차" },
];
(async () => {
  const vite = spawn(
    "node",
    ["node_modules/vite/bin/vite.js", "--port", "5179", "--strictPort"],
    { cwd: d, stdio: "ignore" },
  );
  try {
    for (let i = 0; i < 60; i++) {
      try {
        await fetch("http://localhost:5179");
        break;
      } catch {
        await new Promise((r) => setTimeout(r, 250));
      }
    }
    const b = await chromium.launch();
    const p = await b.newPage({
      viewport: { width: 560, height: 760 },
      deviceScaleFactor: 2,
    });
    let down = false;
    await p.route("**/api/menus.json", (r) =>
      down
        ? r.fulfill({ status: 500, json: { detail: "서버 오류" } })
        : r.fulfill({ json: menus }),
    );
    await p.goto("http://localhost:5179");
    await p.getByRole("heading", { name: "녹차" }).waitFor();
    await p.addStyleTag({
      content: "body{font-family:'Noto Sans KR',sans-serif}",
    });
    await p.waitForTimeout(300);
    const shot = (n, clip) =>
      p.screenshot({ path: path.join(__dirname, "out", n + ".png"), clip });
    await shot("start");
    await p.getByPlaceholder("메뉴 찾기").fill("녹");
    await p.getByRole("button", { name: "차", exact: true }).click();
    await shot("picked");
    await p.getByRole("button", { name: "조건 지우기" }).click();
    await shot("reset_bad");
    fs.writeFileSync(
      path.join(d, "src/components/MenuCard.tsx"),
      fs
        .readFileSync(
          path.join(lesson, "start/src/components/MenuCard.tsx"),
          "utf8",
        )
        .replace(
          "mt-4 rounded-full bg-green-700",
          "hidden mt-4 rounded-full bg-green-700",
        ),
    );
    await p.reload();
    await p.getByRole("heading", { name: "녹차" }).waitFor();
    await p.addStyleTag({
      content: "body{font-family:'Noto Sans KR',sans-serif}",
    });
    await p.waitForTimeout(800);
    await shot("hidden_btn");
    down = true;
    await p.reload();
    await p.getByRole("button", { name: "다시 시도" }).waitFor();
    await p.addStyleTag({
      content: "body{font-family:'Noto Sans KR',sans-serif}",
    });
    await shot("error");
    await b.close();
  } finally {
    vite.kill();
    fs.rmSync(d, { recursive: true });
  }
})();

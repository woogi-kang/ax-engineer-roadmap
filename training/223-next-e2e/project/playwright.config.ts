import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  use: {
    baseURL: "http://localhost:3002",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: "uv run python -m http.server 8000",
      cwd: "../cafe-server",
      url: "http://localhost:8000/api/notice.json",
      reuseExistingServer: true,
    },
    {
      command: "npm run build && npm run start -- -p 3002",
      url: "http://localhost:3002",
      env: { ORDERS_FILE: "orders.e2e.json" },
      timeout: 120_000,
    },
  ],
});

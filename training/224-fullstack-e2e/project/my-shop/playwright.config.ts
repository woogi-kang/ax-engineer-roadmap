import { defineConfig } from "@playwright/test";

process.loadEnvFile("../shop-api/.env");
process.env.DSN = process.env.DSN?.replace("shop_demo", "shop_e2e");
process.env.REDIS_URL = "redis://localhost:6379/2";

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  use: {
    baseURL: "http://localhost:5173",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: "uv run e2e_reset.py && uv run fastapi run",
      cwd: "../shop-api",
      url: "http://localhost:8000/health",
    },
    {
      command: "npm run dev",
      url: "http://localhost:5173",
    },
  ],
});

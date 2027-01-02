// Cloudflare Pages와 GitHub Actions는 레포의 마지막 커밋만 받아요. sitemap과 구조화 데이터의 수정일은
// Git 기록에서 읽으니 빌드 전에 기록을 채워요. 파일 내용은 빼고 받아서 몇 초면 끝나요.
import { execFileSync } from "node:child_process";
import path from "node:path";
import { pathToFileURL } from "node:url";

/** 얕게 받은 레포면 지금 커밋의 기록을 끝까지 받아요. 이미 다 있으면 "full", 받았으면 "fetched", 못 받았으면 "failed"예요. */
export function completeHistory(repo) {
  const git = (...args) => execFileSync("git", args, { cwd: repo, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"], timeout: 120_000, env: { ...process.env, GIT_TERMINAL_PROMPT: "0" } }).trim();
  try {
    if (git("rev-parse", "--is-shallow-repository") !== "true") return "full";
    // PR의 임시 병합 커밋은 어느 브랜치에도 없어서 브랜치 이름 대신 커밋을 적어요
    git("fetch", "--quiet", "--no-tags", "--unshallow", "--filter=blob:none", "origin", git("rev-parse", "HEAD"));
    return git("rev-parse", "--is-shallow-repository") === "false" ? "fetched" : "failed";
  } catch {
    return "failed";
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  // 내 컴퓨터의 레포는 건드리지 않고 빌드 서버에서만 받아요
  if (process.env.CF_PAGES === "1" || process.env.GITHUB_ACTIONS === "true") {
    const repo = process.env.ROADMAP_DIR ? path.resolve(process.env.ROADMAP_DIR) : path.resolve(import.meta.dirname, "../../..");
    const result = completeHistory(repo);
    if (result === "failed") console.warn("fetch-history: 경고 Git 기록을 받지 못했어요. 수정일을 비워 두고 빌드해요.");
    else console.log(`fetch-history: ${result === "full" ? "Git 기록이 모두 있어요." : "Git 기록을 채웠어요."}`);
  }
}

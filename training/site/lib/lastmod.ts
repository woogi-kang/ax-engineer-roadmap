// 페이지 원문이 마지막으로 바뀐 날을 Git 기록에서 읽어요. sitemap.xml과 구조화 데이터의 수정일에 써요.
// 구글은 lastmod가 실제 수정일과 꾸준히 맞을 때만 참고해요. 그래서 모르는 날짜는 지어내지 않고 비워 둬요.
import { execFileSync } from "node:child_process";
import { RM } from "./roadmap";

let cache: Map<string, string> | null = null;

function history(): Map<string, string> {
  if (cache) return cache;
  cache = new Map();
  const git = (...args: string[]) =>
    execFileSync("git", ["-c", "core.quotepath=false", ...args], { cwd: RM, encoding: "utf8", maxBuffer: 256 * 2 ** 20, stdio: ["ignore", "pipe", "ignore"] });
  try {
    // 얕게 받은 레포는 모든 파일이 마지막 커밋 날짜로 보여서 쓰지 않아요. 빌드 서버에서는 scripts/fetch-history.mjs가 먼저 채워요
    if (git("rev-parse", "--is-shallow-repository").trim() !== "false") return cache;
    let date = "";
    for (const line of git("log", "--no-renames", "--format=@%cs", "--name-only").split("\n")) {
      if (/^@\d{4}-\d{2}-\d{2}$/.test(line)) date = line.slice(1);
      else if (line && date) {
        const seen = cache.get(line);
        if (!seen || seen < date) cache.set(line, date);
      }
    }
  } catch {
    cache.clear();
  }
  return cache;
}

/** 레포 맨 위를 기준으로 적은 파일들 가운데 가장 최근에 바뀐 날(YYYY-MM-DD). 모르면 undefined예요. */
export function changedOn(...files: string[]): string | undefined {
  return latest(...files.map((f) => history().get(f)));
}

/**
 * 공개일이나 확인일처럼 원본에 적힌 날과 파일이 바뀐 날 가운데 나중 날. Git 기록이 없으면 undefined예요.
 * 적힌 날만 쓰면 그 뒤에 고친 글이 옛 날짜로 나가요.
 */
export function changedSince(written: string | null | undefined, ...files: string[]): string | undefined {
  const changed = changedOn(...files);
  return changed && latest(written, changed);
}

/** 날짜 글자(YYYY-MM-DD) 가운데 가장 최근 날 */
export function latest(...dates: Array<string | null | undefined>): string | undefined {
  return dates.filter((d): d is string => Boolean(d)).sort().at(-1);
}

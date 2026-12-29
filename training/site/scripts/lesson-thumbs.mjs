// 강의 줄 앞의 작은 그림(content/lesson-thumbs.json)을 <symbol>로 모아 파일 하나로 만들어요. copy-assets.mjs가 불러요.
// 색은 화면의 변수(var(--pri) 등)를 그대로 써서 어두운 화면에서도 맞아요.
import fs from "node:fs";
import path from "node:path";

const SITE = path.resolve(import.meta.dirname, "..");

export async function lessonThumbs(dirs, to) {
  const { _설명, ...pics } = JSON.parse(fs.readFileSync(path.join(SITE, "content", "lesson-thumbs.json"), "utf8"));
  const missing = dirs.filter((d) => !pics[d]);
  if (missing.length) console.warn(`lesson-thumbs: ${missing.join(", ")} 그림이 없어서 책 그림을 넣었어요. content/lesson-thumbs.json에 적어 주세요`);
  const symbols = await Promise.all(dirs.map(async (dir) => {
    let body = pics[dir] ?? "book-open";
    if (!body.startsWith("<")) {
      const { __iconData } = await import(`lucide-react/icons/${body}`);
      const shapes = __iconData.node.map(([tag, { key, ...at }]) => `<${tag} ${Object.entries(at).map(([k, v]) => `${k}="${v}"`).join(" ")}/>`).join("");
      body = `<g transform="translate(23 11) scale(1.0833)" fill="none" stroke="var(--ac)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${shapes}</g>`;
    }
    return `<symbol id="${dir}" viewBox="0 0 72 48">${body}</symbol>`;
  }));
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.writeFileSync(to, `<svg xmlns="http://www.w3.org/2000/svg">${symbols.join("\n")}</svg>\n`);
}

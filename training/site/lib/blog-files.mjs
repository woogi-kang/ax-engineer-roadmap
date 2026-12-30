// 블로그 글(training/blog/<이름>/README.md)을 읽고 양식을 확인해요.
// 화면(lib/blog.ts)과 빌드 전후 검사(scripts/check-blog.mjs, check-build.mjs)가 같이 쓰니 node 기본 모듈만 써요.
import fs from "node:fs";
import path from "node:path";

export const CATEGORIES = ["뉴스", "팁", "후기"];
const REQUIRED = ["title", "date", "category", "summary", "author"];
const OPTIONAL = ["name", "logo", "icon", "cover", "lesson", "updated", "change", "sponsor", "fact"];
/** 분류마다 fact로 꼭 적는 것이에요. 글 제목 아래 칸에 보여요. */
export const FACTS = { 뉴스: ["원문", "확인한 날"], 팁: ["쓴 도구", "확인한 날"], 후기: ["기간", "범위"] };
/** 이 블로그가 처음 알리는 소식에는 다른 원문이 없어요. 이때는 칸을 보여 주지 않아요. */
const OWN = "이 글";
const FACT_MAX = 4;
const SUMMARY_MAX = 120;

/** "[글자](https://주소)"면 글자와 주소로 나눠요. */
const link = (value) => {
  const m = /^\[([^\]]+)\]\((https:\/\/[^\s)]+)\)$/.exec(value);
  return m ? { value: m[1], href: m[2] } : { value, href: null };
};

const isDate = (s) => {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
  const d = new Date(`${s}T00:00:00Z`);
  return !Number.isNaN(d.getTime()) && d.toISOString().startsWith(s);
};

const pair = (raw) => {
  const at = raw.indexOf("|");
  return at < 0 ? [raw.trim(), ""] : [raw.slice(0, at).trim(), raw.slice(at + 1).trim()];
};

/** 맨 위 `---` 사이의 `이름: 값` 줄과 본문을 나눠요. 값은 한 줄 글자만 받아요. fact만 여러 줄 적을 수 있어요. */
export function splitPost(source) {
  const text = source.replace(/^\uFEFF/, "").replace(/\r\n/g, "\n");
  const m = /^---\n([\s\S]*?)\n---(?:\n|$)/.exec(text);
  if (!m) return { meta: {}, facts: [], body: text, errors: ["맨 위에 ---로 감싼 글 정보가 없어요"] };
  const meta = {};
  const facts = [];
  const errors = [];
  for (const line of m[1].split("\n")) {
    if (!line.trim()) continue;
    const kv = /^([a-z]+):\s*(.*)$/.exec(line);
    if (!kv) {
      errors.push(`글 정보는 "이름: 값" 한 줄씩 적어요: ${line}`);
      continue;
    }
    const [, key, raw] = kv;
    if (![...REQUIRED, ...OPTIONAL].includes(key)) errors.push(`모르는 글 정보 ${key}`);
    if (key === "fact") {
      const [name, value] = pair(raw);
      if (!name || !value) errors.push(`fact는 "이름 | 값"으로 적어요: ${raw}`);
      else facts.push({ name, ...link(value) });
      continue;
    }
    if (Object.hasOwn(meta, key)) errors.push(`글 정보 ${key}가 두 번 있어요`);
    meta[key] = raw.trim().replace(/^(["'])(.*)\1$/, "$2");
  }
  return { meta, facts, body: text.slice(m[0].length).trimStart(), errors };
}

/** 코드 칸과 글 속 코드를 뺀 본문이에요. 예제 코드에 적은 태그나 #를 본문으로 잘못 보지 않게 해요. */
const prose = (body) => body.replace(/^(`{3,}|~{3,})[^\n]*\n[\s\S]*?^\1[ \t]*$/gm, "").replace(/`[^`\n]*`/g, "");

/**
 * 본문을 마크다운과 사이트가 따로 그리는 칸으로 나눠요. 칸은 바로 위에 숨은 표시를 적어요. GitHub에서는 표시만 안 보이고 목록과 표로 읽혀요.
 *   <!-- steps -->  번호 목록. 이어지는 단계로 그리고, 굵게 적은 줄은 사람이 확인하는 단계예요
 *   <!-- rows -->   표. 첫 칸은 이름, 둘째 칸은 설명, 셋째 칸은 오른쪽 짧은 글이에요
 *   <!-- button --> 링크 하나. 버튼으로 그려요
 */
export function splitBlocks(body) {
  const blocks = [];
  const errors = [];
  let text = [];
  let fence = "";
  const flush = () => {
    if (text.join("").trim()) blocks.push({ kind: "md", text: text.join("\n").trim() });
    text = [];
  };
  const lines = body.split("\n");
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const f = /^(`{3,}|~{3,})/.exec(line);
    if (f && !fence) fence = f[1];
    else if (f && line.trim() === fence) fence = "";
    const mark = fence ? null : markOf(line.trim());
    if (!mark) {
      text.push(line);
      continue;
    }
    const part = [];
    while (i + 1 < lines.length && lines[i + 1].trim()) part.push(lines[++i].trim());
    const block = BLOCKS[mark]?.(part);
    if (!BLOCKS[mark]) errors.push(`모르는 표시 <!-- ${mark} -->`);
    else if (!block) errors.push(`<!-- ${mark} --> 바로 아래 줄의 모양을 확인해요`);
    else {
      flush();
      blocks.push({ kind: mark, ...block });
    }
  }
  flush();
  return { blocks, errors };
}

/** 숨은 표시의 이름. 영문 소문자 한 낱말이 아니면 글쓴이의 주석으로 보고 그대로 둬요. */
const markOf = (line) => {
  const name = line.startsWith("<!-- ") && line.endsWith(" -->") ? line.slice(5, -4) : "";
  return /^[a-z]+$/.test(name) ? name : null;
};

const BLOCKS = {
  steps(part) {
    const steps = part.map((l) => /^\d+\. (?:\*\*(.+)\*\*|(.+))$/.exec(l)).map((m) => m && { text: m[1] ?? m[2], human: Boolean(m[1]) });
    return steps.length > 1 && steps.every(Boolean) ? { steps } : null;
  },
  rows(part) {
    const cells = part.map((l) => (/^\|.*\|$/.test(l) ? l.slice(1, -1).split("|").map((c) => c.trim()) : null));
    if (cells.length < 3 || cells.some((c) => !c || c.length < 2 || c.length > 3) || !cells[1].every((c) => /^:?-+:?$/.test(c))) return null;
    return { rows: cells.slice(2).map(([title, sub, note = ""]) => ({ title, sub, note })) };
  },
  button(part) {
    const m = part.length === 1 && /^\[([^\]]+)\]\(([^\s)]+)\)$/.exec(part[0]);
    return m ? { label: m[1], href: m[2] } : null;
  },
};

/** 글 하나의 문제를 문장으로 돌려줘요. 없으면 빈 배열이에요. */
export function checkPost(slug, source) {
  const { meta, facts, body, errors } = splitPost(source);
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) errors.push("폴더 이름은 영문 소문자, 숫자, -만 써요");
  for (const key of REQUIRED) if (!meta[key]) errors.push(`글 정보 ${key}가 비었어요`);
  if (meta.category && !CATEGORIES.includes(meta.category)) errors.push(`category는 ${CATEGORIES.join(", ")} 중 하나예요: ${meta.category}`);
  if (meta.date && !isDate(meta.date)) errors.push(`date는 2026-12-28처럼 적어요: ${meta.date}`);
  if (meta.updated && !isDate(meta.updated)) errors.push(`updated는 2026-12-28처럼 적어요: ${meta.updated}`);
  if (isDate(meta.date ?? "") && isDate(meta.updated ?? "") && meta.updated < meta.date) errors.push("updated가 date보다 앞서요");
  if ((meta.summary ?? "").length > SUMMARY_MAX) errors.push(`summary는 ${SUMMARY_MAX}자까지예요(지금 ${meta.summary.length}자)`);
  if (meta.author && !/^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$/.test(meta.author)) errors.push(`author에는 GitHub 아이디만 적어요: ${meta.author}`);

  const text = prose(body);
  if (!text.trim()) errors.push("본문이 비었어요");
  if (/^# /m.test(text)) errors.push("본문에는 # 제목을 쓰지 않아요. 제목은 title에 적고 절은 ##부터 써요");
  if (/!\[\s*\]\(/.test(text)) errors.push("그림에는 무엇이 보이는지 [ ] 안에 적어요");
  if (/<(?:script|iframe|object|embed|form|style)\b/i.test(text) || /<[a-z][^>]*\son[a-z]+\s*=/i.test(text)) errors.push("본문에는 스크립트, 삽입 화면, 입력 양식, 스타일 태그를 넣지 않아요");

  errors.push(...splitBlocks(body).errors);
  if (/\]\(\s*javascript:/i.test(source)) errors.push("javascript: 링크는 쓰지 않아요");

  const own = facts.some((f) => f.name === "원문" && f.value === OWN);
  for (const name of own ? [] : (FACTS[meta.category] ?? [])) {
    if (!facts.some((f) => f.name === name)) errors.push(`${meta.category} 글에는 "fact: ${name} | 값"을 적어요`);
  }
  if (meta.category === "뉴스" && !own && facts.some((f) => f.name === "원문" && !f.href)) errors.push('원문은 "fact: 원문 | [제목](https://주소)"로 적어요');
  if (facts.length > FACT_MAX) errors.push(`fact는 ${FACT_MAX}줄까지예요(지금 ${facts.length}줄)`);
  if (Boolean(meta.updated) !== Boolean(meta.change)) errors.push("updated와 change(무엇을 고쳤는지 한 문장)는 함께 적어요");
  if (meta.cover && !/^\.\/img\/[^/]+\.(?:png|jpg|webp|svg)$/.test(meta.cover) && meta.cover !== "kinds") errors.push(`cover는 ./img/그림이름.png처럼 적어요: ${meta.cover}`);
  return errors;
}

/** 글 목록이에요. 새 글이 위고, 날짜가 같으면 이름 순이에요. 양식이 틀린 글이 있으면 멈춰요. */
export function readPosts(root) {
  const base = path.join(root, "blog");
  const problems = [];
  const posts = [];
  for (const entry of fs.readdirSync(base, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const file = path.join(base, entry.name, "README.md");
    if (!fs.existsSync(file)) {
      problems.push(`blog/${entry.name}: README.md가 없어요`);
      continue;
    }
    const source = fs.readFileSync(file, "utf8");
    problems.push(...checkPost(entry.name, source).map((e) => `blog/${entry.name}/README.md: ${e}`));
    const { meta, facts, body } = splitPost(source);
    const [what, terms] = pair(meta.sponsor ?? "");
    if (/^\.\/img\//.test(meta.cover ?? "") && !fs.existsSync(path.join(base, entry.name, meta.cover))) problems.push(`blog/${entry.name}/README.md: cover 그림이 없어요: ${meta.cover}`);
    posts.push({
      slug: entry.name, title: meta.title, date: meta.date, category: meta.category, summary: meta.summary,
      author: meta.author, name: meta.name || meta.author,
      logo: meta.logo || null, icon: meta.icon || null, cover: meta.cover || null, lesson: meta.lesson || null,
      facts: facts.some((f) => f.name === "원문" && f.value === OWN) ? [] : facts,
      updated: meta.updated || null, change: meta.change || null,
      sponsor: what ? { what, terms } : null,
      body,
    });
  }
  // 정적 내보내기는 글이 하나도 없으면 /blog/<이름>/ 화면을 만들지 못하고 멈춰요.
  if (!posts.length) problems.push("blog/에 글이 하나도 없어요");
  if (problems.length) throw new Error(`블로그 글 확인이 필요해요\n${problems.map((p) => `  - ${p}`).join("\n")}`);
  return posts.sort((a, b) => (a.date === b.date ? a.slug.localeCompare(b.slug, "en") : a.date < b.date ? 1 : -1));
}

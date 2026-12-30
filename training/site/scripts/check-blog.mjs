// 빌드 전에 블로그 글(training/blog/)의 양식을 확인해요. 설치 없이 node만 있으면 돌아요.
// 쓰는 법: node scripts/check-blog.mjs
import path from "node:path";
import { readPosts } from "../lib/blog-files.mjs";

try {
  const posts = readPosts(path.resolve(import.meta.dirname, "../.."));
  console.log(`check-blog: 글 ${posts.length}개의 양식을 확인했어요`);
} catch (err) {
  console.error(`check-blog: ${err.message}`);
  process.exit(1);
}

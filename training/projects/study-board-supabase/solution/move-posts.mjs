// data/posts.json의 글을 posts 표로 한 번만 옮겨요. 다 옮기면 이 파일은 지워요.
import { readFile } from "node:fs/promises";
import { Pool } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

const posts = JSON.parse(await readFile("data/posts.json", "utf8"));

for (const p of posts) {
  await pool.query(
    `insert into posts (id, title, topic, place, capacity, joined, closed, body, created_at)
     values ($1, $2, $3, $4, $5, $6, $7, $8, $9)`,
    [p.id, p.title, p.topic, p.place, p.capacity, p.joined, p.closed, p.body, p.createdAt],
  );
  console.log(`${p.id} ${p.title}`);
}

const { rows } = await pool.query("select count(*) from posts");
console.log(`posts 표에 ${rows[0].count}개가 있어요`);

await pool.end();

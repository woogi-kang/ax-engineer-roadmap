import { Pool } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });
const name = "' or '1'='1"; // 손님이 이름 칸에 친 글자

const sql = `select id, name from menus where name = '${name}'`;
console.log(sql);
const bad = await pool.query(sql);
console.log("이어붙이기:", bad.rowCount, "줄");

const good = await pool.query("select id, name from menus where name = $1", [name]);
console.log("$1:", good.rowCount, "줄");

await pool.end();

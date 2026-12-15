import { Pool } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

const result = await pool.query("select id, name, price, sold_out from menus order by id");
console.log(result.rowCount);
console.log(result.rows);

await pool.end();

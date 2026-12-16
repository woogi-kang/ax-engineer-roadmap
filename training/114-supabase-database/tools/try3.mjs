import { Pool } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });
const name = "할머니's 라떼";

await pool.query(`insert into menus (name, price) values ('${name}', 6500)`);

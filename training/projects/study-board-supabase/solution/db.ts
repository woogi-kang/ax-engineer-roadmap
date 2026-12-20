import "server-only";
import { Pool } from "pg";

const connectionString = process.env.DATABASE_URL;

if (!connectionString) {
  throw new Error("DATABASE_URL이 없어요. .env.local을 확인하세요.");
}

// dev 서버는 파일을 고칠 때마다 이 파일을 다시 읽어요.
// 그때마다 연결 묶음(Pool)을 새로 만들지 않게 globalThis에 하나만 둬요.
const globalForDb = globalThis as unknown as { pool?: Pool };

export const pool = globalForDb.pool ?? new Pool({ connectionString, max: 5 });

if (process.env.NODE_ENV !== "production") {
  globalForDb.pool = pool;
}

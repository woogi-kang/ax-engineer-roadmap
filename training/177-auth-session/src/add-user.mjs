import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { hashPassword } from "./password.mjs";

const [id, password] = process.argv.slice(2);
if (!id || !password || id.includes(".")) {
  throw new Error("아이디와 비밀번호를 적어요. 아이디에는 점을 쓸 수 없어요");
}

const users = existsSync("users.json") ? JSON.parse(readFileSync("users.json", "utf8")) : [];
const others = users.filter((u) => u.id !== id);
writeFileSync("users.json", JSON.stringify([...others, { id, ...hashPassword(password) }], null, 2) + "\n");
console.log(`${id} 저장했어요`);

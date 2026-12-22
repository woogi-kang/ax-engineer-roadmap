import { randomBytes, scryptSync, timingSafeEqual } from "node:crypto";

const COST = { N: 2 ** 14, r: 8, p: 5 };

export function hashPassword(password) {
  const salt = randomBytes(16).toString("hex");
  const hash = scryptSync(password, salt, 32, COST).toString("hex");
  return { salt, hash };
}

export function checkPassword(password, saved) {
  const hash = scryptSync(password, saved.salt, 32, COST);
  return timingSafeEqual(hash, Buffer.from(saved.hash, "hex"));
}

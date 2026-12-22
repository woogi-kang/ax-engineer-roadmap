import { createHmac, timingSafeEqual } from "node:crypto";
import { readFileSync } from "node:fs";
import { checkPassword } from "./password.mjs";

const SECRET = process.env.SESSION_SECRET;
if (!SECRET) throw new Error("SESSION_SECRET이 없어요. .env를 확인해요");
const LIFE = 60 * 60;

export function login(id, password) {
  const users = JSON.parse(readFileSync("users.json", "utf8"));
  const user = users.find((u) => u.id === id);
  return user ? checkPassword(password ?? "", user) : false;
}

function sign(body) {
  return createHmac("sha256", SECRET).update(body).digest("base64url");
}

function makeToken(id) {
  const expires = Math.floor(Date.now() / 1000) + LIFE;
  const body = `${id}.${expires}`;
  return `${body}.${sign(body)}`;
}

function readToken(token) {
  const [id, expires, signature = ""] = token.split(".");
  const received = Buffer.from(signature);
  const expected = Buffer.from(sign(`${id}.${expires}`));
  if (received.length !== expected.length) return null;
  if (!timingSafeEqual(received, expected)) return null;
  if (Number(expires) <= Date.now() / 1000) return null;
  return id;
}

export function sessionCookie(id) {
  return `session=${makeToken(id)}; Path=/; Max-Age=${LIFE}; HttpOnly; SameSite=Lax`;
}

function readSession(req) {
  const cookies = (req.headers.cookie ?? "").split("; ");
  const session = cookies.find((c) => c.startsWith("session="));
  return session?.slice("session=".length);
}

export function getUser(req) {
  const token = readSession(req);
  return token ? readToken(token) : null;
}

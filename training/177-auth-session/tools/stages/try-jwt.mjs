import { createHmac } from "node:crypto";

const part = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
const body = `${part({ alg: "HS256", typ: "JWT" })}.${part({ sub: "a", exp: 1800000000 })}`;
const jwt = `${body}.${createHmac("sha256", "cafe-key").update(body).digest("base64url")}`;

const [head, claims, signature] = jwt.split(".");
console.log(Buffer.from(head, "base64url").toString());
console.log(Buffer.from(claims, "base64url").toString());
console.log(signature.length, "글자 서명");

// scripts/make-demo-key.mjs
// 에뮬레이터 연습용 서비스 계정 값을 만들어 .env.local 끝에 더해요.
// 실행: node scripts/make-demo-key.mjs
import { appendFileSync, readFileSync } from "node:fs";
import { generateKeyPairSync } from "node:crypto";

const FILE = ".env.local";
if (/^FIREBASE_PRIVATE_KEY=.+/m.test(readFileSync(FILE, "utf8"))) {
  console.log(".env.local에 이미 FIREBASE_PRIVATE_KEY가 있어요. 아무것도 바꾸지 않았어요");
  process.exit(0);
}

const { privateKey } = generateKeyPairSync("rsa", {
  modulusLength: 2048,
  publicKeyEncoding: { type: "spki", format: "pem" },
  privateKeyEncoding: { type: "pkcs8", format: "pem" },
});
// 여러 줄짜리 키를 \n 글자가 든 한 줄로 바꿔요
const oneLine = privateKey.replaceAll("\n", "\\n");

appendFileSync(
  FILE,
  `
FIREBASE_PROJECT_ID=demo-queue-ticket
FIREBASE_CLIENT_EMAIL=firebase-adminsdk@demo-queue-ticket.iam.gserviceaccount.com
FIREBASE_PRIVATE_KEY="${oneLine}"
FIRESTORE_EMULATOR_HOST=127.0.0.1:8080
`,
);
console.log("연습용 키를 만들어 .env.local에 네 줄을 더했어요");

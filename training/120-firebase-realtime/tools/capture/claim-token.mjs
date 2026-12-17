// 확인용: 새 직원 계정(staff@example.com)이 웹 SDK로 모든 주문을 지켜보려 해요.
// make-admin 전, make-admin 뒤(토큰 그대로), getIdToken(true)로 토큰을 새로 받은 뒤를 차례로 비교해요.
// 실행: TEST_PW=… node --env-file=.env.local tools120/capture/claim-token.mjs  (작업 폴더 r120에서)
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { initializeApp } from "firebase/app";
import { getFirestore, connectFirestoreEmulator, collection, onSnapshot, orderBy, query, where } from "firebase/firestore";
import { getAuth, connectAuthEmulator, createUserWithEmailAndPassword } from "firebase/auth";
const run = promisify(execFile);
const app = initializeApp({ projectId: "demo-next-cafe", apiKey: "demo-key" });
const db = getFirestore(app);
const auth = getAuth(app);
connectFirestoreEmulator(db, "127.0.0.1", 8380);
connectAuthEmulator(auth, "http://127.0.0.1:9399", { disableWarnings: true });
const out = [];
const say = (s) => { out.push(s); console.log(s); };

function watch(q) {
  // 첫 알림이나 오류 하나를 받으면 구독을 끊고 결과를 돌려줘요
  return new Promise((res) => {
    const stop = onSnapshot(q, (snap) => { stop(); res(`주문 ${snap.size}개를 받았어요`); }, (e) => res(`오류 콜백: ${e.code} · ${e.message}`));
  });
}
const all = query(collection(db, "orders"), orderBy("id", "desc"));

const { user } = await createUserWithEmailAndPassword(auth, "staff@example.com", process.env.TEST_PW);
say("# 1. 가입한 직원 계정 staff@example.com");
say("토큰의 admin: " + (await user.getIdTokenResult()).claims.admin);
say("내 주문만(where userId): " + (await watch(query(collection(db, "orders"), where("userId", "==", user.uid)))));
say("모든 주문(orderBy id): " + (await watch(all)));
say("# 2. make-admin.mjs staff@example.com");
const r = await run("node", ["--env-file=.env.local", "scripts/make-admin.mjs", "staff@example.com"], { encoding: "utf8" });
r.stdout.trim().split("\n").forEach(say);
say("토큰의 admin: " + (await user.getIdTokenResult()).claims.admin);
say("모든 주문(orderBy id): " + (await watch(all)));
say("# 3. getIdToken(true)로 토큰을 새로 받은 뒤");
await user.getIdToken(true);
say("토큰의 admin: " + (await user.getIdTokenResult()).claims.admin);
say("모든 주문(orderBy id): " + (await watch(all)));
import("node:fs").then((fs) => { fs.writeFileSync("/home/claude/w/cap120/t/claim-token.txt", out.join("\n")); process.exit(0); });

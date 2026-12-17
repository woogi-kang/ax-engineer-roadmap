// 가입한 계정 하나를 관리자로 표시해요.
// 실행: node --env-file=.env.local scripts/make-admin.mjs owner@example.com
import { cert, initializeApp } from "firebase-admin/app";
import { getAuth } from "firebase-admin/auth";

initializeApp({
  credential: cert({
    projectId: process.env.FIREBASE_PROJECT_ID,
    clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
    privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
  }),
});

const email = process.argv[2];
const user = await getAuth().getUserByEmail(email);
await getAuth().setCustomUserClaims(user.uid, { admin: true });
console.log(`${email} 계정을 관리자로 표시했어요 (uid: ${user.uid})`);
console.log("다시 로그인해야 새 표시가 토큰에 들어가요");

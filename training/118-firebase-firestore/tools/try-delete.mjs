// 없는 문서를 지우면 어떻게 될까요?
// 실행: node --env-file=.env.local scripts/try-delete.mjs
import { cert, initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";

initializeApp({
  credential: cert({
    projectId: process.env.FIREBASE_PROJECT_ID,
    clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
    privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
  }),
});
const menusRef = getFirestore().collection("menus");

const snap = await menusRef.doc("99").get();
console.log("99번 문서가 있나요?", snap.exists);
await menusRef.doc("99").delete();
console.log("99번을 지웠어요. 오류가 없어요");
process.exit(0);

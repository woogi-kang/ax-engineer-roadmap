// data/menus.json을 Firestore menus 컬렉션에 한 번 옮겨요.
// 실행: node --env-file=.env.local scripts/seed-menus.mjs
import { readFile } from "node:fs/promises";
import { cert, initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";

initializeApp({
  credential: cert({
    projectId: process.env.FIREBASE_PROJECT_ID,
    clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
    privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
  }),
});
const db = getFirestore();

const menus = JSON.parse(await readFile("data/menus.json", "utf8"));
const batch = db.batch();
for (const menu of menus) {
  batch.set(db.collection("menus").doc(String(menu.id)), menu);
}
await batch.commit();
console.log(`메뉴 ${menus.length}개를 옮겼어요`);

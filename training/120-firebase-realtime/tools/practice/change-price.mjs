// 메뉴 하나의 가격을 서버 쪽(Admin SDK)에서 바꿔요.
// 실행: node --env-file=.env.local scripts/change-price.mjs 1 4800
import { cert, initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";

initializeApp({
  credential: cert({
    projectId: process.env.FIREBASE_PROJECT_ID,
    clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
    privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
  }),
});

const [id, price] = process.argv.slice(2);
await getFirestore().collection("menus").doc(id).update({ price: Number(price) });
console.log(`${id}번 메뉴를 ${price}원으로 바꿨어요`);

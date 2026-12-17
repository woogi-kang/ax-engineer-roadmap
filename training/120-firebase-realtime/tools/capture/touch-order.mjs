// 확인용: 가장 최근 주문의 상태를 서버 쪽(Admin SDK)에서 한 번 바꿔요. 구독 수를 셀 때 써요.
import { cert, initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";
initializeApp({ credential: cert({ projectId: process.env.FIREBASE_PROJECT_ID, clientEmail: process.env.FIREBASE_CLIENT_EMAIL, privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n") }) });
const db = getFirestore();
const last = (await db.collection("orders").orderBy("id", "desc").limit(1).get()).docs[0];
const next = last.get("status") === "완료" ? "준비 중" : "완료";
await last.ref.update({ status: next });
console.log(`${last.get("id")}번 주문을 ${next}(으)로 바꿨어요`);

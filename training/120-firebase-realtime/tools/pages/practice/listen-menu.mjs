// 메뉴 문서 하나를 지켜보다가 바뀔 때마다 찍어요. 에뮬레이터에 붙어요.
// 실행: node scripts/listen-menu.mjs
import { initializeApp } from "firebase/app";
import {
  getFirestore, connectFirestoreEmulator, doc, onSnapshot,
} from "firebase/firestore";

const app = initializeApp({ projectId: "demo-next-cafe", apiKey: "demo-key" });
const db = getFirestore(app);
connectFirestoreEmulator(db, "127.0.0.1", 8080);

let count = 0;
const stop = onSnapshot(doc(db, "menus", "1"), (snap) => {
  count += 1;
  console.log(`${count}번째 알림: ${snap.get("name")} ${snap.get("price")}원`);
  if (count === 3) {
    stop(); // 구독을 끊어요. 이 뒤로는 문서가 바뀌어도 안 불려요
    console.log("구독을 끊었어요");
  }
});

// 1단계: 웹 SDK로 tickets 컬렉션에 첫 번호표를 쓰고 모두 읽어요.
// 실행: node scripts/hello-queue.mjs 2   (숫자는 인원이에요)
import { initializeApp } from "firebase/app";
import {
  getFirestore, connectFirestoreEmulator,
  collection, addDoc, getDocs,
} from "firebase/firestore";

const app = initializeApp({ projectId: "demo-queue-ticket", apiKey: "demo-key" });
const db = getFirestore(app);
connectFirestoreEmulator(db, "127.0.0.1", 8080);

const partySize = Number(process.argv[2] ?? 2);
const ref = await addDoc(collection(db, "tickets"), { partySize });
console.log("새 번호표 ID:", ref.id);

const snap = await getDocs(collection(db, "tickets"));
for (const d of snap.docs) console.log(d.id, `${d.data().partySize}명`);
process.exit(0);

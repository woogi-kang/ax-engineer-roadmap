// 다른 파일에서 에뮬레이터를 한 번 더 연결한 경우를 흉내 내요. 이번에는 주소를 localhost로 적었어요.
import { initializeApp } from "firebase/app";
import {
  getFirestore, connectFirestoreEmulator,
  addDoc, collection, serverTimestamp,
} from "firebase/firestore";

const app = initializeApp({ projectId: "demo-next-cafe", apiKey: "demo-key" });
const db = getFirestore(app);
connectFirestoreEmulator(db, "127.0.0.1", 8080);

const ref = await addDoc(collection(db, "reviews"), {
  text: "두 번째 연결 전",
  createdAt: serverTimestamp(),
});
console.log("새 문서 ID:", ref.id);

connectFirestoreEmulator(db, "127.0.0.1", 8080);
console.log("같은 주소로 한 번 더 연결: 지나갔어요");

connectFirestoreEmulator(db, "localhost", 8080);
console.log("다른 주소로 한 번 더 연결: 지나갔어요");
process.exit(0);

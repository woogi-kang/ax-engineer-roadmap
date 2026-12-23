import { initializeApp } from "firebase/app";
import { getFirestore, connectFirestoreEmulator, collection, addDoc, getDocs, serverTimestamp } from "firebase/firestore";

const app = initializeApp({ projectId: "demo-next-cafe", apiKey: "demo-key" });
const db = getFirestore(app);
connectFirestoreEmulator(db, "127.0.0.1", 8080);

const ref = await addDoc(collection(db, "reviews"), {
  text: process.argv[2] ?? "라떼가 고소해요",
  createdAt: serverTimestamp(),
});
console.log("새 문서 ID:", ref.id);

const snap = await getDocs(collection(db, "reviews"));
for (const doc of snap.docs) console.log(doc.id, doc.data().text);
process.exit(0);

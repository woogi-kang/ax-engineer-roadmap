// 보안 규칙이 누구에게 무엇을 허락하는지 확인해요. 4단계와 6단계에서 돌려요.
// 에뮬레이터가 켜져 있고, a·b·owner 세 계정이 같은 비밀번호로 가입해 있어야 해요.
// 실행: TEST_PW=가입할때쓴비밀번호 node scripts/check-rules.mjs
import { initializeApp } from "firebase/app";
import {
  getFirestore, connectFirestoreEmulator, setLogLevel,
  collection, doc, getDoc, getDocs, query, where, setDoc,
} from "firebase/firestore";
import {
  getAuth, connectAuthEmulator, signInWithEmailAndPassword, signOut,
} from "firebase/auth";

const app = initializeApp({ projectId: "demo-queue-ticket", apiKey: "demo-key" });
const db = getFirestore(app);
const auth = getAuth(app);
connectFirestoreEmulator(db, "127.0.0.1", 8080);
connectAuthEmulator(auth, "http://127.0.0.1:9099", { disableWarnings: true });
// 막힐 때마다 SDK가 찍는 긴 로그는 숨기고, 아래 attempt가 찍는 한 줄만 봐요
setLogLevel("silent");

// 한 가지 일을 해 보고 되면 "성공", 규칙에 막히면 "막힘"을 찍어요
async function attempt(label, work) {
  try {
    const result = await work();
    console.log(`  ${label}: 성공${result ? ` (${result})` : ""}`);
  } catch (e) {
    console.log(`  ${label}: 막힘 (${e.code})`);
  }
}

async function checkAll(uid) {
  if (uid) {
    await attempt("내 번호표 읽기", async () => {
      const snap = await getDocs(query(collection(db, "tickets"), where("userId", "==", uid)));
      return `${snap.size}장`;
    });
  }
  await attempt("모든 번호표 읽기", async () => {
    const snap = await getDocs(collection(db, "tickets"));
    return `${snap.size}장`;
  });
  await attempt("지금 부르는 번호 읽기", async () => {
    const snap = await getDoc(doc(db, "queue", "now"));
    return `${snap.get("calling") ?? 0}번`;
  });
  await attempt("번호표 직접 쓰기", () =>
    setDoc(doc(db, "tickets", "999"), { number: 999, partySize: 2, userId: uid ?? "" }),
  );
}

console.log("# 로그인하지 않은 사람");
await checkAll(null);

for (const email of ["a@example.com", "b@example.com", "owner@example.com"]) {
  let user;
  try {
    ({ user } = await signInWithEmailAndPassword(auth, email, process.env.TEST_PW));
  } catch (e) {
    console.log(`# ${email}: 로그인하지 못해서 건너뛰어요 (${e.code})`);
    continue;
  }
  const admin = (await user.getIdTokenResult()).claims.admin === true;
  console.log(`# ${email} (admin: ${admin})`);
  await checkAll(user.uid);
  await signOut(auth);
}
process.exit(0);

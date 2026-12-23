// 관리자 두 명이 같은 순간에 메뉴를 더하면? 트랜잭션 없이 한 번, 트랜잭션으로 한 번 해 봐요.
// 실행: node --env-file=.env.local scripts/race.mjs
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

// 트랜잭션 없이: 마지막 번호를 읽고, 그다음에 따로 써요
async function addPlain(name, price) {
  const last = await menusRef.orderBy("id", "desc").limit(1).get();
  const id = (last.docs[0]?.get("id") ?? 0) + 1;
  await menusRef.doc(String(id)).create({ id, name, price, soldOut: false, image: "/images/new.jpg" });
  return `${name} ${id}번`;
}

// 트랜잭션으로: data/menus.ts의 addMenu와 같아요
async function addTx(name, price) {
  return getFirestore().runTransaction(async (tx) => {
    const last = await tx.get(menusRef.orderBy("id", "desc").limit(1));
    const id = (last.docs[0]?.get("id") ?? 0) + 1;
    tx.create(menusRef.doc(String(id)), { id, name, price, soldOut: false, image: "/images/new.jpg" });
    return `${name} ${id}번`;
  });
}

async function both(label, add) {
  const results = await Promise.allSettled([add("바닐라라떼", 6000), add("콜드브루", 5500)]);
  console.log(`[${label}]`);
  for (const r of results) {
    console.log(r.status === "fulfilled" ? `  ${r.value}으로 더했어요` : `  실패: ${r.reason.message}`);
  }
}

await both("트랜잭션 없이", addPlain);
await menusRef.doc("5").delete();
await both("트랜잭션으로", addTx);
// 실험으로 만든 5번과 6번을 지워요
await menusRef.doc("5").delete();
await menusRef.doc("6").delete();
process.exit(0);

"use client";

import { useState } from "react";
import { collection, doc, getDocs, setDoc } from "firebase/firestore";
import { db } from "@/lib/firebase/client";

// 잘못된 예: 브라우저(웹 SDK)에서 menus에 바로 써 봐요
export default function TryWrite() {
  const [result, setResult] = useState("");

  async function read() {
    const snap = await getDocs(collection(db, "menus"));
    setResult(`읽기 성공: 문서 ${snap.size}개`);
  }

  async function write() {
    try {
      await setDoc(doc(db, "menus", "1"), { price: 100 }, { merge: true });
      setResult("쓰기 성공");
    } catch (err) {
      setResult(String(err));
    }
  }

  return (
    <div className="mt-6 space-y-4">
      <div className="flex gap-3">
        <button onClick={read} className="rounded bg-amber-700 px-4 py-2 text-white">메뉴 읽기</button>
        <button onClick={write} className="rounded bg-red-700 px-4 py-2 text-white">아메리카노 100원으로</button>
      </div>
      <p className="font-mono text-sm break-all">{result}</p>
    </div>
  );
}

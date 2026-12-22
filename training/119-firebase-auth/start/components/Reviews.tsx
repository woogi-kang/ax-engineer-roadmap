"use client";

import { useEffect, useState } from "react";
import {
  addDoc,
  collection,
  getDocs,
  limit,
  orderBy,
  query,
  serverTimestamp,
} from "firebase/firestore";
import { db } from "@/lib/firebase/client";

type Review = { id: string; text: string };

export default function Reviews() {
  const [reviews, setReviews] = useState<Review[]>([]);
  const [text, setText] = useState("");
  const [error, setError] = useState("");

  async function load() {
    const q = query(collection(db, "reviews"), orderBy("createdAt", "desc"), limit(5));
    const snap = await getDocs(q);
    setReviews(snap.docs.map((d) => ({ id: d.id, text: d.data().text })));
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, []);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await addDoc(collection(db, "reviews"), {
        text,
        createdAt: serverTimestamp(),
      });
      setText("");
      await load();
    } catch (err) {
      setError((err as Error).message);
    }
  }

  return (
    <section className="mt-10">
      <h2 className="text-2xl font-bold text-amber-900">손님 한마디</h2>
      <form onSubmit={submit} className="mt-4 flex gap-2">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="한마디 남겨 주세요"
          className="flex-1 rounded border px-3 py-2"
        />
        <button className="rounded bg-amber-700 px-4 py-2 text-white">남기기</button>
      </form>
      {error && <p className="mt-2 text-red-600">{error}</p>}
      <ul className="mt-4 space-y-2">
        {reviews.map((r) => (
          <li key={r.id} className="rounded bg-amber-50 px-3 py-2">
            {r.text}
          </li>
        ))}
      </ul>
    </section>
  );
}

import { useEffect, useState } from "react";
import BookCard from "./BookCard";
import type { Book } from "../data/book";

const ratings = [0, 3, 4, 5];
const activeBtn = "mx-1 rounded-full bg-sky-700 px-4 py-1 font-bold text-white";
const idleBtn = "mx-1 rounded-full bg-sky-100 px-4 py-1 font-bold text-sky-900";

type BookListProps = {
  doneIds: number[];
  onToggle: (id: number) => void;
};

function BookList({ doneIds, onToggle }: BookListProps) {
  const [books, setBooks] = useState<Book[]>([]);
  const [keyword, setKeyword] = useState("");
  const [minRating, setMinRating] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tryCount, setTryCount] = useState(0);

  const shown = books.filter((b) => {
    const word = keyword.trim();
    const matchWord = b.title.includes(word) || b.author.includes(word);
    const matchRating = b.rating >= minRating;
    return matchWord && matchRating;
  });

  useEffect(() => {
    async function loadBooks() {
      setLoading(true);
      setError(null);
      try {
        const res = await fetch("/api/books.json", { cache: "no-cache" });
        if (!res.ok) {
          throw new Error(`서버 응답 오류: ${res.status}`);
        }
        const data = await res.json();
        setBooks(data);
      } catch (err) {
        console.error(err);
        setError("책 목록을 불러오지 못했어요");
      } finally {
        setLoading(false);
      }
    }

    loadBooks();
  }, [tryCount]);

  return (
    <section>
      <input
        className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-sky-300 bg-white px-4 py-2"
        placeholder="제목이나 지은이로 찾기"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      <div className="mt-4 text-center">
        {ratings.map((r) => (
          <button
            key={r}
            className={minRating === r ? activeBtn : idleBtn}
            onClick={() => setMinRating(r)}
          >
            {r === 0 ? "모든 별점" : `${r}점 이상`}
          </button>
        ))}
      </div>
      {loading && (
        <p className="mt-6 text-center text-lg text-sky-700">
          책 목록을 불러오는 중이에요
        </p>
      )}
      {error && (
        <div className="mx-auto mt-6 max-w-sm rounded-xl bg-red-50 p-4 text-center font-bold text-red-700">
          <p>{error}</p>
          <button
            className="mt-3 rounded-full bg-red-700 px-5 py-2 text-white"
            onClick={() => setTryCount(tryCount + 1)}
          >
            다시 시도
          </button>
        </div>
      )}
      {!loading && !error && (
        <p className="mt-4 text-center text-sky-700">{shown.length}권</p>
      )}
      {!loading && !error && shown.length === 0 && (
        <p className="mt-4 text-center text-sky-700">찾는 책이 없어요</p>
      )}
      {shown.map((b) => (
        <BookCard
          key={b.id}
          id={b.id}
          title={b.title}
          author={b.author}
          rating={b.rating}
          done={doneIds.includes(b.id)}
          onToggle={onToggle}
        />
      ))}
    </section>
  );
}

export default BookList;

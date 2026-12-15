"use client";

export default function Error({ retry }: { retry: () => void }) {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-red-700">
        메뉴를 불러오지 못했어요.
      </p>
      <button
        className="mt-4 rounded-full bg-red-700 px-5 py-2 text-white"
        onClick={() => retry()}
      >
        다시 시도
      </button>
    </main>
  );
}

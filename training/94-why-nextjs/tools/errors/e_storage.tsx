export default function Home() {
  const saved = localStorage.getItem("cart");

  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <h1 className="text-center text-4xl font-bold text-amber-900">
        우리 카페 메뉴
      </h1>
      <p>장바구니: {saved ?? "비었어요"}</p>
    </main>
  );
}

function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <h1 className="text-center text-4xl font-bold text-amber-900">우리 카페 메뉴</h1>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">아메리카노</h2>
        <p className="mt-2 text-lg text-amber-700">4500원</p>
        <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">담기</button>
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">라떼</h2>
        <p className="mt-2 text-lg text-amber-700">5000원</p>
        <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">담기</button>
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">모카</h2>
        <p className="mt-2 text-lg text-amber-700">5500원</p>
        <button className="mt-4 rounded-lg bg-amber-700 px-4 py-2 font-bold text-white">담기</button>
      </div>
    </main>
  );
}

export default App;

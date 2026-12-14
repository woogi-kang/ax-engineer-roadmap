import OrderButton from "./OrderButton";

function DessertList() {
  return (
    <section>
      <h2 className="mt-10 text-center text-2xl font-bold text-amber-900">디저트</h2>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">치즈케이크</h2>
        <p className="mt-2 text-lg text-amber-700">6000원</p>
        <OrderButton />
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">쿠키</h2>
        <p className="mt-2 text-lg text-amber-700">3000원</p>
        <OrderButton />
      </div>
    </section>
  );
}

export default DessertList;

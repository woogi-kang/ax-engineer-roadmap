import OrderButton from "./components/OrderButton";

function MenuList() {
  return (
    <section>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">아메리카노</h2>
        <p className="mt-2 text-lg text-amber-700">4500원</p>
        <OrderButton />
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">라떼</h2>
        <p className="mt-2 text-lg text-amber-700">5000원</p>
        <OrderButton />
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">모카</h2>
        <p className="mt-2 text-lg text-amber-700">5500원</p>
        <OrderButton />
      </div>
    </section>
  );
}

export default MenuList;

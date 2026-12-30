import { useEffect, useState } from "react";
import ProductCard from "./ProductCard";
import SearchBox from "./SearchBox";
import type { Product } from "../data/products";

const categories = ["전체", "문구", "차", "소품"];
const activeBtn = "rounded-full bg-amber-700 px-4 py-1 font-bold text-white";
const idleBtn = "rounded-full bg-amber-200 px-4 py-1 font-bold text-amber-900";

type ProductListProps = {
  onAdd: (product: Product) => void;
};

function ProductList({ onAdd }: ProductListProps) {
  const [products, setProducts] = useState<Product[]>([]);
  const [keyword, setKeyword] = useState("");
  const [category, setCategory] = useState("전체");
  const [hideSold, setHideSold] = useState(false);
  const [maxPrice, setMaxPrice] = useState(10000);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tryCount, setTryCount] = useState(0);

  const shown = products.filter((p) => {
    const matchName = p.name.includes(keyword.trim());
    const matchCategory = category === "전체" || p.category === category;
    const matchSold = !hideSold || !p.soldOut;
    const matchPrice = p.price <= maxPrice;
    return matchName && matchCategory && matchSold && matchPrice;
  });
  const hasCategory = products.some((p) => p.category);
  const picks = products.filter((p) => !p.soldOut && p.price <= 4500);

  function reset() {
    setKeyword("");
    setCategory("전체");
    setHideSold(false);
    setMaxPrice(10000);
  }

  useEffect(() => {
    async function loadProducts() {
      setLoading(true);
      setError(null);
      try {
        const res = await fetch("/api/products");
        if (!res.ok) {
          throw new Error(`서버 응답 오류: ${res.status}`);
        }
        const data = await res.json();
        setProducts(data);
      } catch (err) {
        console.error(err);
        setError("상품을 불러오지 못했어요");
      } finally {
        setLoading(false);
      }
    }

    loadProducts();
  }, [tryCount]);

  useEffect(() => {
    document.title = keyword ? `${keyword} 찾는 중 - 우리 문구` : "우리 문구";
  }, [keyword]);

  return (
    <section>
      <p className="mx-auto mt-4 max-w-sm rounded-xl bg-amber-100 px-4 py-2 text-center font-bold text-amber-900">
        오늘의 추천: {picks.map((p) => p.name).join(", ")}
      </p>
      <SearchBox keyword={keyword} onSearch={setKeyword} />
      {hasCategory && (
        <div className="mt-4 flex justify-center gap-2">
          {categories.map((c) => (
            <button
              key={c}
              className={category === c ? activeBtn : idleBtn}
              onClick={() => setCategory(c)}
            >
              {c}
            </button>
          ))}
        </div>
      )}
      <div className="mt-3 flex justify-center gap-2">
        <button
          className={maxPrice === 10000 ? activeBtn : idleBtn}
          onClick={() => setMaxPrice(10000)}
        >
          전체 가격
        </button>
        <button
          className={maxPrice === 5000 ? activeBtn : idleBtn}
          onClick={() => setMaxPrice(5000)}
        >
          5000원 이하
        </button>
      </div>
      <label className="mt-4 flex items-center justify-center gap-2 text-amber-900">
        <input
          type="checkbox"
          checked={hideSold}
          onChange={(e) => setHideSold(e.target.checked)}
        />
        품절 빼기
      </label>
      <p className="mt-4 text-center text-amber-700">{shown.length}개</p>
      <button
        className="mx-auto mt-4 block rounded-lg border border-amber-300 px-4 py-1 text-amber-900"
        onClick={reset}
      >
        조건 지우기
      </button>
      {loading && (
        <p className="mt-6 text-center text-lg text-amber-700">
          상품을 불러오는 중이에요…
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
      {!loading && !error && shown.length === 0 && (
        <p className="mt-4 text-center text-amber-700">찾는 상품이 없어요</p>
      )}
      {shown.map((p) => (
        <ProductCard
          key={p.id}
          id={p.id}
          name={p.name}
          price={p.price}
          soldOut={p.soldOut}
          onAdd={() => onAdd(p)}
        />
      ))}
    </section>
  );
}

export default ProductList;

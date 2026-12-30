import ProductCard from "@/components/ProductCard";
import Notice from "@/components/Notice";
import { getProducts } from "@/data/products";

export default async function ProductPage() {
  const list = await getProducts();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">상품</h1>
      <div className="mt-6 space-y-3">
        <Notice />
        {list.map((p) => (
          <ProductCard
            key={p.id}
            id={p.id}
            name={p.name}
            price={p.price}
            soldOut={p.soldOut}
          />
        ))}
      </div>
    </main>
  );
}

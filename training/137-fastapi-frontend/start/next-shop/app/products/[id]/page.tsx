import { notFound } from "next/navigation";
import Link from "next/link";
import { getProducts } from "@/data/products";

export default async function ProductDetail({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const products = await getProducts();
  const product = products.find((m) => m.id === Number(id));

  if (!product) {
    notFound();
  }

  const next = products.find((m) => m.id === product.id + 1);

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">{product.name}</h1>
      <p className="mt-2 text-2xl text-amber-700">{product.price}원</p>
      {product.soldOut && (
        <p className="mt-2 font-bold text-red-700">오늘은 품절이에요</p>
      )}
      <div className="mt-6 flex gap-6 text-amber-800 underline">
        <Link href="/products">← 상품 목록</Link>
        {next && <Link href={`/products/${next.id}`}>다음: {next.name} →</Link>}
      </div>
    </main>
  );
}

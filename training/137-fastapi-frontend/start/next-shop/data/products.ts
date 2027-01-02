export type Product = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export async function getProducts(): Promise<Product[]> {
  const res = await fetch("http://localhost:8000/api/products.json");
  if (!res.ok) {
    throw new Error(`상품 서버 응답 오류: ${res.status}`);
  }
  return res.json();
}

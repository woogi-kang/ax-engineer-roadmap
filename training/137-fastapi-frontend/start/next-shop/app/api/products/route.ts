import { getProducts } from "@/data/products";

export async function GET() {
  const products = await getProducts();
  return Response.json(products.filter((p) => !p.soldOut));
}

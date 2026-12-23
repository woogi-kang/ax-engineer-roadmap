import { connection } from "next/server";
import { z } from "zod";
import { addOrder, getOrders, OrderError } from "@/data/orders";
import { getUser } from "@/lib/auth";

const OrderSchema = z.object({
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().positive(),
      }),
    )
    .min(1),
});

export async function GET() {
  await connection();
  const orders = await getOrders();
  return Response.json(orders);
}

export async function POST(request: Request) {
  const user = await getUser();
  if (!user) {
    return Response.json({ error: "로그인이 필요해요" }, { status: 401 });
  }
  const body = await request.json().catch(() => null);
  const result = OrderSchema.safeParse(body);
  if (!result.success) {
    return Response.json(
      { error: "주문 내용을 확인해 주세요" },
      { status: 400 },
    );
  }

  try {
    const order = await addOrder(user, result.data.items);
    return Response.json(order, { status: 201 });
  } catch (error) {
    if (error instanceof OrderError) {
      return Response.json({ error: error.message }, { status: 400 });
    }
    throw error;
  }
}

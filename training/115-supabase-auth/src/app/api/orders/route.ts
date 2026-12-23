import { connection } from "next/server";
import { z } from "zod";
import { addOrder, getOrders, OrderError } from "@/data/orders";
import { denyUnlessAdmin, getUserId } from "@/lib/auth";

const OrderSchema = z.object({
  customer: z.string().trim().min(1),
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
  const denied = await denyUnlessAdmin();
  if (denied) return denied;
  const orders = await getOrders();
  return Response.json(orders);
}

export async function POST(request: Request) {
  const userId = await getUserId();
  if (!userId) {
    return Response.json({ error: "로그인하고 주문해 주세요" }, { status: 401 });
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
    const order = await addOrder(
      result.data.customer,
      result.data.items,
      userId,
    );
    return Response.json(order, { status: 201 });
  } catch (error) {
    if (error instanceof OrderError) {
      return Response.json({ error: error.message }, { status: 400 });
    }
    throw error;
  }
}

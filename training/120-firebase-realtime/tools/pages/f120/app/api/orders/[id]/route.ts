import { z } from "zod";
import { deleteOrder, updateOrderStatus } from "@/data/orders";
import { getUser } from "@/lib/auth";

const StatusSchema = z.object({
  status: z.enum(["준비 중", "완료"]),
});

export async function PATCH(
  request: Request,
  { params }: RouteContext<"/api/orders/[id]">,
) {
  const user = await getUser();
  if (!user?.admin) {
    return Response.json({ error: "관리자만 할 수 있어요" }, { status: 403 });
  }
  const { id } = await params;
  const body = await request.json().catch(() => null);
  const result = StatusSchema.safeParse(body);
  if (!result.success) {
    return Response.json(
      { error: "status는 '준비 중'이나 '완료'여야 해요" },
      { status: 400 },
    );
  }

  const order = await updateOrderStatus(Number(id), result.data.status);
  if (!order) {
    return Response.json({ error: "없는 주문이에요" }, { status: 404 });
  }
  return Response.json(order);
}

export async function DELETE(
  _request: Request,
  { params }: RouteContext<"/api/orders/[id]">,
) {
  const user = await getUser();
  if (!user?.admin) {
    return Response.json({ error: "관리자만 할 수 있어요" }, { status: 403 });
  }
  const { id } = await params;
  const deleted = await deleteOrder(Number(id));
  if (!deleted) {
    return Response.json({ error: "없는 주문이에요" }, { status: 404 });
  }
  return new Response(null, { status: 204 });
}

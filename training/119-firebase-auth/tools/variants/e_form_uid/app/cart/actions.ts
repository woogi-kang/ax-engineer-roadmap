"use server";

import { z } from "zod";
import { addOrder, OrderError } from "@/data/orders";
import { getUser } from "@/lib/auth";

const OrderSchema = z.object({
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().positive(),
      }),
      "장바구니 내용을 읽지 못했어요",
    )
    .min(1, "장바구니가 비어 있어요"),
});

export type OrderFormState = {
  message: string;
  orderId?: number;
  needLogin?: boolean;
  errors?: {
    items?: string[];
  };
};

function readItems(formData: FormData): unknown {
  try {
    return JSON.parse(String(formData.get("items") ?? "[]"));
  } catch {
    return null;
  }
}

export async function placeOrder(
  prevState: OrderFormState,
  formData: FormData,
): Promise<OrderFormState> {
  const user = await getUser();
  if (!user) {
    return { message: "로그인하고 주문해 주세요", needLogin: true };
  }

  const result = OrderSchema.safeParse({ items: readItems(formData) });
  if (!result.success) {
    return {
      message: "주문 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
    };
  }

  try {
    // 잘못된 예: 누구 주문인지 폼이 보낸 userId를 그대로 믿어요
    const userId = String(formData.get("userId") ?? "");
    const order = await addOrder({ uid: userId, name: user.name }, result.data.items);
    return { message: `${order.id}번 주문을 받았어요`, orderId: order.id };
  } catch (error) {
    if (error instanceof OrderError) {
      return { message: error.message };
    }
    throw error;
  }
}

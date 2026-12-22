"use server";

import { z } from "zod";
import { addOrder, OrderError } from "@/data/orders";

const OrderSchema = z.object({
  customer: z.string().trim().min(1, "주문하는 분 이름을 적어 주세요"),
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
  errors?: {
    customer?: string[];
    items?: string[];
  };
  customer?: string;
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
  const customer = String(formData.get("customer") ?? "");
  const result = OrderSchema.safeParse({
    customer,
    items: readItems(formData),
  });

  if (!result.success) {
    return {
      message: "주문 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      customer,
    };
  }

  try {
    const order = await addOrder(result.data.customer, result.data.items);
    return { message: `${order.id}번 주문을 받았어요`, orderId: order.id };
  } catch (error) {
    if (error instanceof OrderError) {
      return { message: error.message, customer };
    }
    throw error;
  }
}

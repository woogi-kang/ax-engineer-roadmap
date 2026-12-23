"use server";

import { z } from "zod";
import { addOrder, OrderError } from "@/data/orders";
import { createClient } from "@/lib/supabase/server";

const OrderSchema = z.object({
  customer: z.string().trim().min(1, "주문하는 분 이름을 적어 주세요"),
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().positive(),
      }),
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

export async function placeOrder(
  prevState: OrderFormState,
  formData: FormData,
): Promise<OrderFormState> {
  const customer = String(formData.get("customer") ?? "");
  const result = OrderSchema.safeParse({
    customer,
    items: JSON.parse(String(formData.get("items") ?? "[]")),
  });

  if (!result.success) {
    return {
      message: "주문 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      customer,
    };
  }

  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const userId = data?.claims?.sub;
  if (!userId) {
    return { message: "로그인하고 주문해 주세요", customer };
  }

  try {
    const order = await addOrder(
      result.data.customer,
      result.data.items,
      userId,
    );
    return { message: `${order.id}번 주문을 받았어요`, orderId: order.id };
  } catch (error) {
    if (error instanceof OrderError) {
      return { message: error.message, customer };
    }
    throw error;
  }
}

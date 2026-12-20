"use server";

import { z } from "zod";
import { callNext, issueTicket } from "@/data/tickets";
import { getUser, requireAdmin } from "@/lib/auth";

const TicketSchema = z.object({
  partySize: z.coerce
    .number({ error: "인원은 숫자로 골라 주세요" })
    .int("인원은 정수로 골라 주세요")
    .min(1, "1명부터 받아요")
    .max(6, "6명까지 받아요"),
});

export type TicketFormState = {
  message: string;
  needLogin?: boolean;
};

// 손님: 번호표 뽑기
export async function takeTicket(
  prevState: TicketFormState,
  formData: FormData,
): Promise<TicketFormState> {
  const user = await getUser();
  if (!user) {
    return { message: "로그인하고 번호표를 뽑아 주세요", needLogin: true };
  }

  const result = TicketSchema.safeParse({ partySize: formData.get("partySize") });
  if (!result.success) {
    return {
      message: z.flattenError(result.error).fieldErrors.partySize?.[0] ?? "인원을 확인해 주세요",
    };
  }

  const ticket = await issueTicket(user, result.data.partySize);
  return { message: `${ticket.number}번 번호표를 뽑았어요` };
}

export type CallState = { message: string };

// 가게: 다음 번호 부르기
export async function callNextTicket(): Promise<CallState> {
  await requireAdmin();
  const number = await callNext();
  return { message: number ? `${number}번 손님을 불렀어요` : "기다리는 손님이 없어요" };
}

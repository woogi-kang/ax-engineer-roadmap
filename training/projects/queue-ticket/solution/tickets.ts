import "server-only";
import { adminDb } from "@/lib/firebase/admin";

export type Ticket = {
  number: number;
  partySize: number;
  userId: string;
  status: "대기" | "호출";
  createdAt: string;
};

// 문서 ID는 번호표 번호를 글자로 바꾼 값이에요 ("1", "2", ...)
const ticketsRef = adminDb.collection("tickets");
// 지금 부르는 번호를 담는 문서 하나예요
const nowRef = adminDb.collection("queue").doc("now");

export async function issueTicket(
  user: { uid: string },
  partySize: number,
): Promise<Ticket> {
  // 마지막 번호를 읽고 다음 번호로 쓰는 일을 한 번에 해요
  return adminDb.runTransaction(async (tx) => {
    const last = await tx.get(ticketsRef.orderBy("number", "desc").limit(1));
    const ticket: Ticket = {
      number: (last.docs[0]?.get("number") ?? 0) + 1,
      partySize,
      // 누구 번호표인지는 폼이 아니라 서버가 확인한 세션에서 가져와요
      userId: user.uid,
      status: "대기",
      createdAt: new Date().toISOString(),
    };
    tx.create(ticketsRef.doc(String(ticket.number)), ticket);
    return ticket;
  });
}

// 다음 번호를 불러요. 기다리는 번호표가 없으면 null이에요
export async function callNext(): Promise<number | null> {
  return adminDb.runTransaction(async (tx) => {
    // 트랜잭션 안에서는 읽기를 먼저, 쓰기를 나중에 해요
    const now = await tx.get(nowRef);
    const next = (now.get("calling") ?? 0) + 1;
    const nextRef = ticketsRef.doc(String(next));
    const ticket = await tx.get(nextRef);
    if (!ticket.exists) {
      return null;
    }
    tx.set(nowRef, { calling: next });
    tx.update(nextRef, { status: "호출" });
    return next;
  });
}

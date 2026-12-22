import { revalidateTag } from "next/cache";
import { denyUnlessAdmin } from "@/lib/auth";

export async function GET() {
  const denied = await denyUnlessAdmin();
  if (denied) return denied;
  revalidateTag("notice", "max");
  return Response.json({ revalidated: true });
}

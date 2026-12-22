import { revalidateTag } from "next/cache";
import { denyUnlessAdmin } from "@/lib/auth";

export async function GET() {
  const denied = await denyUnlessAdmin();
  if (denied) return denied;
  revalidateTag("menus", { expire: 0 });
  return Response.json({ revalidated: true });
}

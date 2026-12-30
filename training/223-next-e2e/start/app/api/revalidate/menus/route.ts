import { revalidateTag } from "next/cache";

export async function GET() {
  revalidateTag("menus", { expire: 0 });
  return Response.json({ revalidated: true });
}

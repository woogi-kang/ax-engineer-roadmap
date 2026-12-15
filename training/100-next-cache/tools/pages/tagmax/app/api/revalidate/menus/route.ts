import { revalidateTag } from "next/cache";

export async function GET() {
  revalidateTag("menus", "max");
  return Response.json({ revalidated: true });
}

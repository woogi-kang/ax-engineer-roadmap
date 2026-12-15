import { revalidateTag } from "next/cache";

export async function GET() {
  revalidateTag("menus");
  return Response.json({ revalidated: true });
}

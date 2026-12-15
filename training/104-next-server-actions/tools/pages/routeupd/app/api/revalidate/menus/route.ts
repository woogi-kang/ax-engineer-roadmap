import { updateTag } from "next/cache";

export async function GET() {
  updateTag("menus");
  return Response.json({ revalidated: true });
}

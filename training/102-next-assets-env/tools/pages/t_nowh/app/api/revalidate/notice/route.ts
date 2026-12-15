import { revalidateTag } from "next/cache";

export async function GET() {
  revalidateTag("notice", "max");
  return Response.json({ revalidated: true });
}

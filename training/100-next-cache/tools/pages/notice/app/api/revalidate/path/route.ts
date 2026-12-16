import { revalidatePath } from "next/cache";

export async function GET() {
  revalidatePath("/menu");
  return Response.json({ revalidated: true });
}

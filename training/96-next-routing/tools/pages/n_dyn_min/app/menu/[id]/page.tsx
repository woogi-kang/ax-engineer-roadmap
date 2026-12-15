export default async function MenuDetail({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">{id}번 메뉴</h1>
    </main>
  );
}

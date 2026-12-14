export default function MenuLayout({ children }: LayoutProps<"/menu">) {
  return (
    <section>
      <h2 className="bg-amber-100 px-10 py-3 text-lg font-bold text-amber-900">
        메뉴판 · 아메리카노는 샷 추가가 무료예요
      </h2>
      {children}
    </section>
  );
}

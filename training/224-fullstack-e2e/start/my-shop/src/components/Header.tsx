type HeaderProps = {
  count: number;
};

export default function Header({ count }: HeaderProps) {
  return (
    <header>
      <h1 className="text-center text-4xl font-bold text-amber-900">
        우리 문구 상품
      </h1>
      <p className="mt-2 text-center text-amber-700">
        고객센터는 매일 9시부터 21시까지 열어요
      </p>
      <p className="mx-auto mt-6 max-w-sm rounded-xl bg-amber-900 p-4 text-center text-lg font-bold text-white">
        장바구니 {count}개
      </p>
    </header>
  );
}

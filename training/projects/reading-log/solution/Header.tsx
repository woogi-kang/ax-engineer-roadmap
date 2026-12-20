type HeaderProps = {
  doneCount: number;
};

function Header({ doneCount }: HeaderProps) {
  return (
    <header>
      <h1 className="text-center text-4xl font-bold text-sky-900">
        내 독서 기록
      </h1>
      <p className="mt-2 text-center text-sky-700">다 읽은 책 {doneCount}권</p>
    </header>
  );
}

export default Header;

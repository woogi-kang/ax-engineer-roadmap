type SearchBoxProps = {
  keyword: string;
  onSearch: (text: string) => void;
};

function SearchBox({ keyword, onSearch }: SearchBoxProps) {
  return (
    <input
      className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
      placeholder="메뉴 찾기"
      value={keyword}
      onChange={(e) => onSearch(e.target.value)}
    />
  );
}

export default SearchBox;

const notices = [
  "12월 25일은 쉬어요",
  "텀블러를 가져오면 300원 빼 드려요",
  "디카페인으로 바꿀 수 있어요",
];

function Notice() {
  return (
    <ul className="mx-auto mt-6 max-w-sm rounded-2xl bg-amber-100 p-6 text-amber-900">
      {notices.map((text) => (
        <li key={text}>· {text}</li>
      ))}
    </ul>
  );
}

export default Notice;

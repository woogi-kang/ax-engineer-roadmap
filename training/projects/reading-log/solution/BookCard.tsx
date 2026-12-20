type BookCardProps = {
  id: number;
  title: string;
  author: string;
  rating: number;
  done: boolean;
  onToggle: (id: number) => void;
};

function BookCard({
  id,
  title,
  author,
  rating,
  done,
  onToggle,
}: BookCardProps) {
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-sky-200 bg-white p-6 shadow-md">
      <h2 className="text-2xl font-bold text-sky-900">
        {title}
        {done && (
          <span className="ml-2 rounded-full bg-green-100 px-3 py-1 text-sm font-bold text-green-700">
            다 읽음
          </span>
        )}
      </h2>
      <p className="mt-2 text-sky-700">{author}</p>
      <p className="mt-1 font-bold text-amber-600">별점 {rating}점</p>
      <button
        className="mt-4 rounded-full bg-sky-700 px-5 py-2 font-bold text-white"
        onClick={() => onToggle(id)}
      >
        {done ? "읽는 중으로 되돌리기" : "다 읽었어요"}
      </button>
    </div>
  );
}

export default BookCard;

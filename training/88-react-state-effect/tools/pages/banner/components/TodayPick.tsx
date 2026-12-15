import { useEffect, useState } from "react";

const picks = ["아메리카노", "모카", "녹차"];

function TodayPick() {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const id = setInterval(() => {
      setIndex((prev) => (prev + 1) % picks.length);
    }, 3000);

    return () => {
      clearInterval(id);
    };
  }, []);

  return (
    <p className="mx-auto mt-6 max-w-sm rounded-2xl bg-amber-900 p-4 text-center text-lg font-bold text-white">
      오늘의 추천: {picks[index]}
    </p>
  );
}

export default TodayPick;

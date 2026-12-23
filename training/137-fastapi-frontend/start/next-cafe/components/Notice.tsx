import { readFileSync } from "fs";

export default function Notice() {
  const text = readFileSync("data/notice.txt", "utf8");

  return (
    <p className="mt-4 rounded-xl bg-amber-100 p-4 text-amber-900">{text}</p>
  );
}

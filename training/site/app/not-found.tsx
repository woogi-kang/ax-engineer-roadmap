import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { PageHead } from "@/components/ui";

const go = [
  ["홈", "/"],
  ["개발 기초", "/lectures/"],
] as const;

export default function NotFound() {
  return (
    <>
      <PageHead eyebrow="404" title="없는 주소예요" lede="주소가 바뀌었거나 아직 없는 화면이에요. 상단의 돋보기나 목차를 눌러 찾아보세요." />
      <ul className="rows" aria-label="갈 곳">
        {go.map(([t, h]) => (
          <li key={h}>
            <Link className="row" href={h}>
              <span className="tx">
                <b>{t}</b>
              </span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}

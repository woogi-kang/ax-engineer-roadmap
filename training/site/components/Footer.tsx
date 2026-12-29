import Link from "next/link";
import { COPYRIGHT, FOOTER_LINKS, REPO_URL } from "@/lib/site";
import ThemeToggle from "./ThemeToggle";

/** 바닥글. 로고와 글꼴의 라이선스, 문의 주소는 이용 안내(/legal/)에 있어요. */
export default function Footer() {
  return (
    <footer className="ft">
      <div className="ft-row">
        <nav aria-label="이용 정보">
          {FOOTER_LINKS.map(([title, href]) => (
            <Link key={href} href={href}>
              {title}
            </Link>
          ))}
          <a href={REPO_URL} target="_blank" rel="noopener noreferrer">GitHub</a>
        </nav>
        <ThemeToggle />
      </div>
      <p>{COPYRIGHT}가 만들고 MIT 라이선스로 공개해요.</p>
    </footer>
  );
}

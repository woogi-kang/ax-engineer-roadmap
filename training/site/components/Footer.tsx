import Link from "next/link";
import { roadmap, ROADMAP_URL } from "@/lib/roadmap";
import { CONTACT, COPYRIGHT, FOOTER_LINKS, NAME } from "@/lib/site";

export default function Footer() {
  const r = roadmap();
  return (
    <footer className="ft">
      <div className="ft-head">
        <span className="ft-brand">{NAME}</span>
        <nav aria-label="이용 정보">
          {FOOTER_LINKS.map(([title, href]) => (
            <Link key={href} href={href}>
              {title}
            </Link>
          ))}
        </nav>
      </div>
      <b>공익 목적으로 만드는 오픈소스 공개 자료예요. 가입이나 결제 없이 누구나 처음부터 끝까지 보고 활용할 수 있어요.</b>
      <p>
        로드맵, 강의 교안·슬라이드, 실습 코드와 플랫폼 전체{" "}
        <a href={ROADMAP_URL}>ax-engineer-roadmap</a> {r.version} ·{" "}
        <a href={`${ROADMAP_URL}/blob/main/LICENSE`}>MIT License</a> (© 2026 {COPYRIGHT})
      </p>
      <p>
        로고: devicon(MIT), Simple Icons(CC0). 각 로고의 상표는 그 소유자에게 있어요. 고칠 곳과 질문은{" "}
        <a href={`mailto:${CONTACT}`}>{CONTACT}</a>으로 보내주세요.
      </p>
    </footer>
  );
}

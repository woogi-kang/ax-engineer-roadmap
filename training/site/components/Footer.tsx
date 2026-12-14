import Link from "next/link";
import { roadmap, ROADMAP_URL } from "@/lib/roadmap";
import { CONTACT, COPYRIGHT } from "@/lib/site";

export default function Footer() {
  const r = roadmap();
  return (
    <footer className="ft">
      <nav aria-label="이용 정보">
        <Link href="/start/">시작하기</Link>
        <Link href="/glossary/">용어 사전</Link>
        <Link href="/updates/">소식</Link>
        <Link href="/legal/">이용 안내</Link>
      </nav>
      <b>공익 목적으로 만드는 공개 자료예요. 가입이나 결제 없이 누구나 처음부터 끝까지 볼 수 있어요.</b>
      <p>
        로드맵과 플랫폼 코드  <a href={ROADMAP_URL}>ax-engineer-roadmap</a> {r.version}, MIT License
      </p>
      <p>교안  © 2026 {COPYRIGHT}. 개인 학습에 자유롭게 보되, 허락 없이 옮겨 싣거나 고쳐 배포할 수 없어요.</p>
      <p>
        로고: devicon(MIT), Simple Icons(CC0). 각 로고의 상표는 그 소유자에게 있어요. 고칠 곳과 질문은 <a href={`mailto:${CONTACT}`}>{CONTACT}</a>으로 보내주세요.
      </p>
    </footer>
  );
}

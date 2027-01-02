import Link from "next/link";
import { BookOpen, FolderGit2, LetterText, Mail, MessageCircle } from "lucide-react";
import { CONTACT, COPYRIGHT, FOOTER_FIND, REPO_URL } from "@/lib/site";
import { roadmap } from "@/lib/roadmap";
import FooterPath from "./FooterPath";
import ThemeToggle from "./ThemeToggle";
import "./footer.css";

/** 바닥글. 배우는 순서, 찾아보기, 이용 정보를 나눠 두고, 배우는 순서는 첫 화면의 노선 그림과 같은 모양이에요. */
export default function Footer() {
  const { version } = roadmap();
  return (
    <footer className="ft">
      <div className="ft-in">
        <div className="ft-about">
          <Link className="brand" href="/">
            <span className="mk" aria-hidden="true" />
            <b>AI/AX 엔지니어 로드맵</b>
          </Link>
          <p>업무에 AI를 붙이는 엔지니어가 되는 길을 무료 강의와 실습으로 안내해요.</p>
        </div>
        <FooterPath />
        <nav aria-labelledby="ft-find">
          <b id="ft-find">찾아보기</b>
          <ul>
            {FOOTER_FIND.map(([title, href]) => <li key={href}><Link href={href}>{title}</Link></li>)}
          </ul>
        </nav>
        <nav aria-labelledby="ft-info">
          <b id="ft-info">이용 정보</b>
          <ul className="ft-ic">
            <li><Link href="/legal/"><BookOpen aria-hidden="true" />이용 안내</Link></li>
            <li><Link href="/legal/#oss"><LetterText aria-hidden="true" />글꼴과 로고 출처</Link></li>
            <li><a href={REPO_URL} target="_blank" rel="noopener noreferrer"><FolderGit2 aria-hidden="true" />GitHub 저장소</a></li>
            <li><a href={`${REPO_URL}/issues`} target="_blank" rel="noopener noreferrer"><MessageCircle aria-hidden="true" />잘못된 곳 알리기</a></li>
            <li><a href={`mailto:${CONTACT}`}><Mail aria-hidden="true" />메일 보내기</a></li>
          </ul>
        </nav>
      </div>
      <div className="ft-end">
        <p>
          <span>© 2026 {COPYRIGHT}</span>
          <a href={`${REPO_URL}/blob/main/LICENSE`} target="_blank" rel="noopener noreferrer">MIT 라이선스</a>
          {version && <a href={`${REPO_URL}/releases`} target="_blank" rel="noopener noreferrer">{version}</a>}
        </p>
        <ThemeToggle />
      </div>
    </footer>
  );
}

// AX 화면의 접는 줄이에요. 시안처럼 이름과 화살표만 두고, 누르면 아래로 펼쳐져요.
import { ChevronRight } from "lucide-react";
import "@/app/ax/study.css";

export default function Fold({ id, title, html, children, open }: {
  id?: string;
  /** 글자 이름. 글 속 코드가 든 이름은 html로 넘겨요 */
  title?: React.ReactNode;
  html?: string;
  children: React.ReactNode;
  open?: boolean;
}) {
  return (
    <details className="ax-fold" id={id} open={open}>
      <summary>
        {html ? <span dangerouslySetInnerHTML={{ __html: html }} /> : <span>{title}</span>}
        <ChevronRight aria-hidden="true" />
      </summary>
      <div className="ax-fold-in">{children}</div>
    </details>
  );
}

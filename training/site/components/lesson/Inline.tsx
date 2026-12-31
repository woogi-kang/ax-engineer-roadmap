import { renderInline } from "@/lib/inline";

/** `코드`가 섞인 짧은 글 */
export function Inline({ children }: { children: string }) {
  return <span dangerouslySetInnerHTML={{ __html: renderInline(children) }} />;
}

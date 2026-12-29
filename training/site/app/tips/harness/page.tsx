import Link from "next/link";

// 에이전트 심화 목록은 /tips/로 합쳤어요. 예전 주소로 들어온 사람을 그 자리로 보내요.
export const metadata = { title: "에이전트 심화", robots: { index: false } };
export default function HarnessMoved() {
  return (
    <>
      <meta httpEquiv="refresh" content="0; url=/tips/#harness" />
      <p className="note moved">
        에이전트 심화 목록은 <Link href="/tips/#harness">실전 심화</Link> 화면으로 옮겼어요.
      </p>
    </>
  );
}

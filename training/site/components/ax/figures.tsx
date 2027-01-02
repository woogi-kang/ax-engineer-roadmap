// AX 강의 글에 들어가는 그림이에요. 넓은 화면과 휴대폰에 다른 그림을 써서 글자가 작아지지 않게 해요.
import type { ReactNode } from "react";

type Tone = "" | "ac" | "ok" | "warn";
const Box = ({ x, y, w, h, tone = "", r = 10 }: { x: number; y: number; w: number; h: number; tone?: Tone; r?: number }) => <rect className={`bx ${tone}`} x={x} y={y} width={w} height={h} rx={r} />;
const Txt = ({ x, y, z = 16, tone = "", w = 600, a = "middle", children }: { x: number; y: number; z?: number; tone?: Tone | "mute"; w?: number; a?: "start" | "middle" | "end"; children: ReactNode }) => (
  <text className={tone} x={x} y={y} fontSize={z} fontWeight={w} textAnchor={a}>{children}</text>
);
const Ln = ({ d, tone = "", w = 2, dash }: { d: string; tone?: Tone; w?: number; dash?: boolean }) => <path className={`ln ${tone}`} d={d} strokeWidth={w} strokeDasharray={dash ? "6 6" : undefined} />;

function Pair({ label, wide, narrow }: { label: string; wide: [number, number, ReactNode]; narrow: [number, number, ReactNode] }) {
  return (
    <>
      {([["wide", wide], ["narrow", narrow]] as const).map(([k, [w, h, body]]) => (
        <svg key={k} className={`axf ${k}`} viewBox={`0 0 ${w} ${h}`} role="img" aria-label={label}>{body}</svg>
      ))}
    </>
  );
}

function lost(m: boolean): [number, number, ReactNode] {
  const W = m ? 350 : 760, bw = m ? 96 : 170, x2 = W - bw - 2, mid = (bw + x2) / 2 + 1, xa = bw + 12, xb = x2 - 10, big = m ? 20 : 24;
  return [W, 160, (
    <>
      <Box x={2} y={14} w={bw} h={132} r={12} />
      <Box x={x2} y={14} w={bw} h={132} r={12} />
      <Txt x={2 + bw / 2} y={48}>내 앱</Txt>
      <Txt x={x2 + bw / 2} y={48}>주문 서버</Txt>
      <Txt x={2 + bw / 2} y={92} z={big} w={700} tone="ac">K1</Txt>
      <Txt x={x2 + bw / 2} y={92} z={big} w={700} tone="ok">B-71</Txt>
      <Txt x={2 + bw / 2} y={120} z={14} w={500} tone="mute">요청 번호</Txt>
      <Txt x={x2 + bw / 2} y={120} z={14} w={500} tone="mute">접수 번호</Txt>
      <Ln d={`M${xa} 56H${xb}M${xb - 9} 48l9 8l-9 8`} tone="ac" w={2.4} />
      <Txt x={mid} y={44} z={15} tone="ac">{m ? "접수 요청" : "접수해 주세요"}</Txt>
      <Ln d={`M${xb} 108H${mid + 16}M${mid - 16} 108H${xa}`} tone="warn" w={2.4} dash />
      <Ln d={`M${mid - 7} 101l14 14M${mid + 7} 101l-14 14`} tone="warn" w={2.8} />
      <Txt x={mid} y={138} z={15} tone="warn">{m ? "끊김" : "답이 끊겼어요"}</Txt>
    </>
  )];
}
/** 답이 끊긴 접수: 앱의 K1은 서버에 닿아 B-71이 됐는데, 돌아오는 답이 끊겼어요 */
export function LostReply() {
  return <Pair label="앱은 K1로 접수를 요청했고 서버는 B-71을 만들었지만 답이 끊겼어요" wide={lost(false)} narrow={lost(true)} />;
}

const STATES: [string, Tone][] = [["승인 대기", "ac"], ["승인됨", ""], ["접수 중", ""], ["완료", "ok"]];
function pathWide(): [number, number, ReactNode] {
  const bw = 136, xs = STATES.map((_, i) => 4 + i * 205), q = xs[2] + bw / 2, e = xs[3] + bw / 2;
  return [760, 180, (
    <>
      {STATES.map(([t, tone], i) => <g key={t}><Box x={xs[i]} y={30} w={bw} h={48} tone={tone} /><Txt x={xs[i] + bw / 2} y={60} z={17}>{t}</Txt></g>)}
      {[0, 1, 2].map((i) => <Ln key={i} d={`M${xs[i] + bw + 8} 54h${205 - bw - 16}m-8 -7l8 7l-8 7`} />)}
      <Txt x={xs[0] + bw / 2} y={20} z={15} tone="ac">담당자가 확인</Txt>
      <Ln d={`M${q} 84v36M${q - 7} 113l7 7l7 -7`} tone="warn" />
      <Txt x={q - 12} y={108} z={15} tone="warn" a="end">답이 끊기면</Txt>
      <Box x={q - 85} y={126} w={170} h={48} tone="warn" />
      <Txt x={q} y={156} z={17}>서버에 물어봐요</Txt>
      <Ln d={`M${q + 91} 150H${e}V84M${e - 7} 92l7 -8l7 8`} />
    </>
  )];
}
function pathNarrow(): [number, number, ReactNode] {
  const bw = 150, c = 4 + bw / 2;
  return [350, 310, (
    <>
      {STATES.map(([t, tone], i) => {
        const y = 4 + i * 84;
        return <g key={t}><Box x={4} y={y} w={bw} h={48} tone={tone} /><Txt x={c} y={y + 30}>{t}</Txt>{i < 3 && <Ln d={`M${c} ${y + 54}v22M${c - 7} ${y + 69}l7 7l7 -7`} />}</g>;
      })}
      <Txt x={94} y={72} z={14} tone="ac" a="start">담당자가 확인</Txt>
      <Ln d="M160 196h46M198 189l8 7l-8 7" tone="warn" />
      <Box x={212} y={172} w={132} h={48} tone="warn" />
      <Txt x={278} y={202} z={15}>서버에 물어봐요</Txt>
      <Ln d="M278 226v54H162M170 273l-8 7l8 7" />
      <Txt x={182} y={166} z={14} tone="warn" a="start">답이 끊기면</Txt>
    </>
  )];
}
/** 승인부터 완료까지 요청이 지나가는 길 */
function ApprovalPath() {
  return <Pair label="승인 대기, 승인됨, 접수 중, 완료 순서로 가고 답이 끊기면 서버에 물어봐요" wide={pathWide()} narrow={pathNarrow()} />;
}

const FIGURES: Record<string, () => ReactNode> = { "approval-path": ApprovalPath };

/** 교안 HTML을 그리되, <!-- 그림:이름 --> 자리에는 그 그림을 넣어요 */
export function StudyHtml({ html }: { html: string }) {
  return html.split(/<!-- 그림:([a-z-]+) -->/).map((part, i) => {
    if (i % 2) {
      const Figure = FIGURES[part];
      if (!Figure) throw new Error(`없는 그림 ${part}`);
      return <figure className="ax-figure" key={i}><Figure /></figure>;
    }
    return part.trim() ? <div className="prose" key={i} dangerouslySetInnerHTML={{ __html: part }} /> : null;
  });
}

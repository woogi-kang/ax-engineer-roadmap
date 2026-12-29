// 로컬 LLM 소식의 그림: 모델을 받아 두면 인터넷 없이 내 컴퓨터에서 답해요.
function Laptop({ width, screen, edge, className, title, note }: { width: number; screen: number; edge: number; className: string; title: number; note: number }) {
  const [c, y] = [width / 2, 20];
  const [left, right] = [c - screen / 2, c + screen / 2];
  const far = width - edge - 60;
  const mid = (right + far) / 2;
  return (
    <svg className={className} viewBox={`0 0 ${width} 140`} width={width} height={140} role="img" aria-label="모델을 받아 두면 인터넷 없이 내 컴퓨터에서 답해요">
      <rect className="lp-screen" x={left} y={y} width={screen} height={96} rx={10} />
      <path className="lp-base" d={`M${left - 18} ${y + 108}H${right + 18}`} />
      <text className="lp-name" x={c} y={y + 46} fontSize={title}>내 컴퓨터</text>
      <text className="lp-note" x={c} y={y + 72} fontSize={note}>질문과 답이 여기서 끝나요</text>
      <rect className="lp-end" x={edge} y={y + 26} width={60} height={44} rx={8} />
      <text x={edge + 30} y={y + 54} fontSize={15}>모델</text>
      <path className="lp-in" d={`M${edge + 68} ${y + 48}H${left - 8}M${left - 16} ${y + 41}l8 7l-8 7`} />
      <rect className="lp-end" x={far} y={y + 26} width={60} height={44} rx={8} />
      <text className="lp-out" x={far + 30} y={y + 54} fontSize={14}>인터넷</text>
      <path className="lp-cut" strokeDasharray="5 5" d={`M${right + 8} ${y + 48}H${far - 8}`} />
      <path className="lp-cut lp-x" d={`M${mid - 6} ${y + 42}l12 12m0 -12l-12 12`} />
    </svg>
  );
}
export default function LaptopPicture() {
  return (
    <figure className="lp">
      <Laptop className="is-wide" width={760} screen={260} edge={60} title={20} note={15} />
      <Laptop className="is-narrow" width={350} screen={150} edge={8} title={17} note={12.5} />
    </figure>
  );
}

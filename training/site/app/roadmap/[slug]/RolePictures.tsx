// 역할 모델 화면의 그림이에요. 글은 모두 화면 글자로도 읽을 수 있게 이름을 달아요.
const LOOP = ["업무 파악", "흐름 재설계", "작게 구현", "운영과 복구", "현업 적용", "규칙으로 정리"];

/** 화살표 하나. 끝에서 7px 물러난 두 점을 이어요. */
function arrow(x1: number, y1: number, x2: number, y2: number) {
  const t = Math.atan2(y2 - y1, x2 - x1);
  const p = (d: number) => `${(x2 - 7 * Math.cos(t + d)).toFixed(1)} ${(y2 - 7 * Math.sin(t + d)).toFixed(1)}`;
  return `M${x1} ${y1}L${x2} ${y2}M${p(0.6)}L${x2} ${y2}L${p(-0.6)}`;
}

function Loop({ width, box, small }: { width: number; box: number; small?: boolean }) {
  const [x1, x2, x3] = [0, 1, 2].map((i) => width / 6 + (width / 3) * i);
  const [top, bottom, half, gap] = [44, 170, box / 2, 6];
  const at = [[x1, top], [x2, top], [x3, top], [x3, bottom], [x2, bottom], [x1, bottom]];
  return (
    <svg className={small ? "is-narrow" : "is-wide"} viewBox={`0 0 ${width} 214`} width={width} height={214} role="img" aria-label="업무 파악부터 규칙 정리까지 이어지고, 배운 것을 다음 업무 파악에 써요">
      {at.map(([x, y], i) => (
        <g key={LOOP[i]}>
          <rect className={i ? "rl-box" : "rl-box on"} x={x - half} y={y - 24} width={box} height={48} rx={10} />
          <text x={x} y={y + 6} fontSize={small ? 15 : 17}>{LOOP[i]}</text>
        </g>
      ))}
      <path className="rl-line" d={arrow(x1 + half + gap, top, x2 - half - gap, top)} />
      <path className="rl-line" d={arrow(x2 + half + gap, top, x3 - half - gap, top)} />
      <path className="rl-line" d={arrow(x3, top + 24 + gap, x3, bottom - 24 - gap)} />
      <path className="rl-line" d={arrow(x3 - half - gap, bottom, x2 + half + gap, bottom)} />
      <path className="rl-line" d={arrow(x2 - half - gap, bottom, x1 + half + gap, bottom)} />
      <path className="rl-line on" d={arrow(x1, bottom - 24 - gap, x1, top + 24 + gap)} />
    </svg>
  );
}

/** 일이 끝나는 곳: 여섯 단계가 한 바퀴 돌아요 */
export function WorkLoop() {
  return (
    <figure className="rl-loop">
      <Loop width={760} box={170} />
      <Loop width={350} box={92} small />
    </figure>
  );
}

const X = [40, 110, 180];
const Dots = ({ at, y, r, on = [] }: { at: number[]; y: number; r: number; on?: number[] }) => at.map((x, i) => <circle key={x} className={on.includes(i) ? "on" : undefined} cx={x} cy={y} r={r} />);

function Inside() {
  return (
    <svg viewBox="0 0 220 88" width={220} height={88} aria-hidden="true">
      {X.map((x, i) => (
        <g key={x}>
          <rect className="og-team" x={x - 28} y={10} width={56} height={64} rx={8} />
          <Dots at={[x - 16, x, x + 16]} y={42} r={5.5} on={i === 1 ? [2] : []} />
        </g>
      ))}
    </svg>
  );
}
function Center({ shared }: { shared?: boolean }) {
  return (
    <svg viewBox="0 0 220 88" width={220} height={88} aria-hidden="true">
      <path className={shared ? "og-wire on" : "og-wire"} d="M110 26L40 62M110 26V62M110 26L180 62" />
      {shared ? <rect className="og-hub" x={86} y={4} width={48} height={30} rx={8} /> : <rect className="og-hub" x={76} y={4} width={68} height={30} rx={8} />}
      <Dots at={shared ? [102, 118] : [94, 110, 126]} y={19} r={5.5} on={[0, 1, 2]} />
      {X.map((x) => (
        <g key={x}>
          <rect className="og-team" x={x - 24} y={58} width={48} height={26} rx={6} />
          <Dots at={[x - 9]} y={71} r={4.5} />
          <Dots at={[x + 9]} y={71} r={shared ? 5.5 : 4.5} on={shared ? [0] : []} />
        </g>
      ))}
    </svg>
  );
}

const SEATS = [
  { pic: <Inside />, name: "현업 팀 안에", good: "막히는 곳이 바로 보여요", bad: "팀마다 따로 만들기 쉬워요" },
  { pic: <Center />, name: "가운데 한 팀으로", good: "데이터와 권한을 한곳에서 맞춰요", bad: "현업 문제보다 플랫폼이 앞서기 쉬워요" },
  { pic: <Center shared />, name: "가운데와 현업이 나눠서", good: "기준을 지키며 빨리 움직여요", bad: "누가 맡는지 흐려지기 쉬워요" },
];

/** 조직에서 앉는 자리 세 가지 */
export function Seats() {
  return (
    <ul className="og">
      {SEATS.map((s) => (
        <li key={s.name}>
          <span className="og-pic">{s.pic}</span>
          <h3>{s.name}</h3>
          <p>{s.good}</p>
          <p className="muted">{s.bad}</p>
        </li>
      ))}
    </ul>
  );
}

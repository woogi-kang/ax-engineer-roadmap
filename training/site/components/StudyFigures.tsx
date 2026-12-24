// 수업 안의 작은 비교 그림이에요. 값은 각 수업 본문에 적힌 숫자와 같아요.
import "./study-figures.css";

/** 지체상금률 비교(/ax/workbench/). 사내 상한은 볼 수 있는 역할에게만 선으로 보여 줘요. */
export function RateBars({ spec, rate, limit }: { spec: string; rate: number; limit: number | null }) {
  const w = (v: number) => `${(v / 0.16) * 100}%`;
  const rows = [
    { t: `시방서 ${spec}`, v: rate, c: limit === null ? undefined : rate > limit ? "bad" : undefined },
    { t: "국가계약법 기준", v: 0.125, c: "q" },
  ];
  return (
    <figure className="fg">
      <figcaption>하루 지체상금률(늦으면 하루마다 무는 비율)</figcaption>
      <div className="fg-bars">
        {rows.map((r) => (
          <div className="fg-row" key={r.t}>
            <span>{r.t}</span>
            <span className="fg-track">
              <i className={r.c} style={{ width: w(r.v) }} />
              {limit !== null && <span className="fg-limit" style={{ left: w(limit) }} />}
            </span>
            <b>{r.v}%</b>
          </div>
        ))}
        {limit === null && (
          <div className="fg-row">
            <span>사내 상한</span>
            <span className="fg-track fg-none" />
            <b>권한 없음</b>
          </div>
        )}
      </div>
      <p className="fg-note">{limit === null ? "사내 상한은 법무팀과 임원만 볼 수 있어요." : `검은 선이 사내 상한 ${limit.toFixed(2)}%예요.`}</p>
    </figure>
  );
}

/** 두 버전의 담당자 시간(/tips/harness/operations/) */
export function ReviewTime() {
  return (
    <figure className="fg">
      <figcaption>담당자 시간이 같아도 쓰는 곳은 달라요</figcaption>
      <div className="fg-bars">
        <div className="fg-row">
          <span>A · 95점 이상</span>
          <span className="fg-track"><i style={{ width: "100%" }}>검토 12건 × 3분</i></span>
          <b>36분</b>
        </div>
        <div className="fg-row">
          <span>B · 90점 이상</span>
          <span className="fg-track">
            <i style={{ width: `${(30 / 36) * 100}%` }}>검토 10건 × 3분</i>
            <i className="bad" style={{ width: `${(6 / 36) * 100}%` }}>정정 6분</i>
          </span>
          <b>36분</b>
        </div>
      </div>
    </figure>
  );
}

function Seq({ again, label, answer }: { again: string; label: string; answer: string }) {
  const arrow = (y: number, back: boolean, cls: string, m: string) => (
    <>
      <path className={cls} d={back ? `M300 ${y} H${cls === "gone" ? 190 : 72}` : `M60 ${y} H288`} />
      {cls !== "gone" && <path className={m} d={back ? `M60 ${y} l12 -6 v12 z` : `M300 ${y} l-12 -6 v12 z`} />}
    </>
  );
  return (
    <svg viewBox="0 0 360 236" role="img" aria-label={label}>
      <text x="60" y="16" textAnchor="middle">앱</text>
      <text x="300" y="16" textAnchor="middle">주문 시스템</text>
      <path className="pole" d="M60 26 V230 M300 26 V230" />
      <text x="180" y="48" textAnchor="middle">K1로 접수 요청</text>
      {arrow(58, false, "go", "m1")}
      <text x="180" y="96" textAnchor="middle" className="err">응답이 끊겨요</text>
      {arrow(106, true, "gone", "")}
      <path d="M178 99 l14 14 m0 -14 l-14 14" stroke="var(--err)" strokeWidth="3" />
      <text x="180" y="146" textAnchor="middle">{again}로 다시 요청</text>
      {arrow(156, false, "go", "m1")}
      <text x="180" y="196" textAnchor="middle">{answer}</text>
      {arrow(206, true, "back", "m2")}
    </svg>
  );
}

/** 응답이 끊긴 뒤 같은 번호와 새 번호로 다시 보낼 때(/ax/projects/approval/) */
export function RetrySequence() {
  return (
    <figure className="fg fg-seq">
      <figcaption>주문 시스템이 요청 번호를 저장해 둘 때, 응답이 끊긴 뒤 다시 보내면</figcaption>
      <div>
        <h3>같은 번호 K1로 보낼 때</h3>
        <Seq again="K1" answer="처음 접수를 돌려줘요" label="K1로 요청한 뒤 응답이 끊겨 K1로 다시 요청하면 주문 시스템이 처음 접수를 돌려줘요." />
        <p><b>접수 1건</b></p>
      </div>
      <div>
        <h3>새 번호 K2로 보낼 때</h3>
        <Seq again="K2" answer="새 접수를 또 만들어요" label="K1로 요청한 뒤 응답이 끊겨 새 번호 K2로 다시 요청하면 주문 시스템이 접수를 하나 더 만들어요." />
        <p><b>접수 2건</b></p>
      </div>
    </figure>
  );
}

/** 사고 한 시간의 시간선(/tips/harness/operations/ 중단과 복구) */
export function IncidentTimeline() {
  return (
    <figure className="fg fg-time">
      <figcaption>9시 배포부터 10시 신고까지</figcaption>
      <ol>
        <li><b>9시</b><span>v3 배포</span></li>
        <li className="many">
          <b>그사이</b>
          <span>자동 안내 9건 발송</span>
          <span className="dots" aria-hidden="true">{Array.from({ length: 9 }, (_, i) => <i key={i} />)}</span>
        </li>
        <li className="bad"><b>10시</b><span>R09 고객이 다시 문의</span></li>
        <li className="wait">
          <b>지금</b>
          <span>발송 대기 2건</span>
          <span className="dots" aria-hidden="true"><i /><i /></span>
        </li>
      </ol>
      <p className="fg-note">채운 점은 이미 나가서 다시 읽을 안내이고, 빈 점은 아직 멈출 수 있는 안내예요.</p>
    </figure>
  );
}

const SCOPE = [
  ["하네스", "규칙, 권한, 검사까지 묶은 환경 전체"],
  ["그래프", "단계와 갈림길"],
  ["루프", "도구를 쓰며 반복하기"],
  ["컨텍스트", "모델에게 보여 줄 자료"],
  ["프롬프트", "질문 한 문장"],
];

/** 다듬는 범위가 넓어지는 관계(/extras/agent-harness/) */
export function HarnessScope() {
  const box = (n: number): React.ReactNode => (
    <div className={n ? "in" : undefined}>
      <p><b>{SCOPE[n][0]}</b> {SCOPE[n][1]}</p>
      {SCOPE[n + 1] && box(n + 1)}
    </div>
  );
  return (
    <figure className="fg fg-nest">
      <figcaption>하네스는 AI 코딩 도구에 규칙, 권한, 검사를 붙인 환경이에요</figcaption>
      {box(0)}
    </figure>
  );
}

/** metadata가 보이는 세 자리(/chapters/101-next-metadata/) */
export function MetadataPlaces() {
  return (
    <figure className="fg fg-meta">
      <figcaption>page에 적은 두 줄이 화면 밖 세 곳에 나타나요</figcaption>
      <pre>
        <code>
          title: <mark className="t">&quot;가게 소개&quot;</mark>,{"\n"}description: <mark className="d">&quot;작은 동네 카페예요…&quot;</mark>
        </code>
      </pre>
      <dl>
        <div>
          <dt>브라우저 탭</dt>
          <dd><mark className="t">가게 소개</mark> | 우리 카페</dd>
        </div>
        <div>
          <dt>검색 결과</dt>
          <dd><mark className="t">가게 소개</mark> | 우리 카페<br /><mark className="d">작은 동네 카페예요…</mark></dd>
        </div>
        <div>
          <dt>메신저 공유 카드</dt>
          <dd><mark className="t">가게 소개</mark><br /><mark className="d">작은 동네 카페예요…</mark></dd>
        </div>
      </dl>
    </figure>
  );
}

const NOW: [string, number, string?][] = [
  ["상담원이 문의를 읽어요", 5],
  ["주문 담당자의 답을 기다려요", 120, "wait"],
  ["주문과 배송 기록을 대조해요", 10],
  ["팀장 승인을 기다려요", 60, "wait"],
  ["환불하고 고객에게 답해요", 5],
];

/** 현재 업무 흐름의 작은 예(/roadmap/02-workflow-discovery/) */
export function CurrentFlow() {
  return (
    <figure className="fg">
      <figcaption>예를 들면 이렇게 그려요: 환불 문의 한 건, 200분</figcaption>
      <div className="fg-bars">
        {NOW.map(([t, m, kind]) => (
          <div className="fg-row fg-now" key={t}>
            <span>{t}</span>
            <span className="fg-track"><i className={kind && "q"} style={{ width: `${(m / 120) * 100}%` }} /></span>
            <b>{m}분</b>
          </div>
        ))}
      </div>
      <p className="fg-note">가상의 숫자예요. 회색이 기다린 시간이고 200분 가운데 180분이에요. 배송 기록이 없으면 이 순서를 벗어나는데, 이런 예외도 옆에 적어요.</p>
    </figure>
  );
}

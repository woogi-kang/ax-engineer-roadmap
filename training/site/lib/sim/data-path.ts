// "데이터가 밖으로 나갑니까?" 시뮬레이션(/ax/sim/data-path/)의 자료와 채점 규칙이에요.
// 화면과 테스트(scripts/sim-data-path.test.mjs)가 같은 함수를 써요. 기관, 사람, 문서, 주소는 모두 지어낸 것이에요.
// 정답표를 따로 두지 않아요. 자료의 줄마다 무엇을 말하는지 적어 두고, 답과 경로를 거기에 대 봐요.

// ───────── 곳과 구간 ─────────
/** 지도 좌표. 팔각형으로 놓아서, 어느 두 곳을 이어도 선이 다른 곳의 상자를 가로지르지 않아요. */
export const MAP = { w: 360, h: 470, boxW: 84, boxH: 46, border: 206 } as const;
export const PLACES = {
  pc: { name: "교사 PC", x: 124, y: 62, inside: true },
  gw: { name: "교육청 서버", x: 314, y: 150, inside: true },
  log: { name: "교육청 기록 저장소", x: 46, y: 150, inside: true },
  inner: { name: "교육청 안 AI 모델", x: 236, y: 62, inside: true },
  relay: { name: "공급사 중계 서버", x: 46, y: 350, inside: false },
  vlog: { name: "공급사 오류 보관함", x: 124, y: 438, inside: false },
  sub: { name: "다시 맡은 업체", x: 236, y: 438, inside: false },
  model: { name: "외부 AI 회사", x: 314, y: 350, inside: false },
} as const;
export type PlaceId = keyof typeof PLACES;
/** 질문이 움직이는 방향까지 담은 구간. "pc>gw"는 교사 PC에서 교육청 서버로 가는 길이에요. */
export type Link = `${PlaceId}>${PlaceId}`;
export const ends = (l: Link) => l.split(">") as [PlaceId, PlaceId];
export const linkName = (l: Link) => { const [a, b] = ends(l); return `${PLACES[a].name}에서 ${PLACES[b].name}까지`; };

// ───────── 자료 ─────────
export const TOPICS = {
  out: "질문이 교육청 밖으로 나가는지",
  where: "AI 모델이 교육청 안에 있는지",
  log: "교육청에 질문 원문이 남는지",
  mask: "개인정보를 가리고 보내는지",
  train: "모델 회사가 질문을 학습에 쓰는지",
  vkeep: "교육청 밖에 질문이 남는지",
  modelkeep: "모델 회사가 30일 안에 지우는지",
  sub: "다른 업체에 다시 맡기고 있는지",
  contract: "계약서로 자료를 요구할 수 있는지",
  basis: "안내문을 기록을 보고 썼는지",
} as const;
export type Topic = keyof typeof TOPICS;
type YesNo = "yes" | "no";
/** 어떤 줄이 한 가지 일을 두고 하는 말. `but`이 있으면 그 까닭 때문에 근거로 쓰지 못해요. */
type Tell = { v: YesNo; but?: string };
type Trace = { on: Link; but?: string; not?: true };
export type Line = { id: string; text: string; tells?: Partial<Record<Topic, Tell>>; traces?: Trace[] };
export type DocId = "notice" | "diagram" | "access" | "contract" | "vendor" | "memo";
export type Paper = { id: DocId; name: string; from: string; nature: string; lines: Line[] };

const LEAFLET = "안내문은 설명하려고 쓴 글이에요. 실제 접속을 본 기록이 아니에요.";
const PLAN = "개통하기 전에 그린 계획이에요. 그대로 만들었는지는 이 그림으로 알 수 없어요.";

export const PAPERS: Paper[] = [
  {
    id: "notice", name: "교직원 안내문", from: "교육정보과, 3월 4일", nature: "설명하려고 쓴 글",
    lines: [
      { id: "n1", text: "‘수업 도우미’는 교육청이 전 교직원에게 제공하는 AI 서비스입니다." },
      { id: "n2", text: "입력하신 내용은 외부로 나가지 않으니 안심하고 사용하시기 바랍니다.", tells: { out: { v: "no", but: LEAFLET } } },
      { id: "n3", text: "질문과 답변은 교육청 안에만 보관됩니다.", tells: { vkeep: { v: "no", but: LEAFLET }, log: { v: "yes", but: LEAFLET } } },
      { id: "n4", text: "(문서 정보) 작성일 2월 20일. 참고 자료: 구축 제안서 붙임 구성도", tells: { basis: { v: "no" } } },
    ],
  },
  {
    id: "diagram", name: "시스템 구성도", from: "구축 제안서 붙임, 작년 10월", nature: "개통하기 전에 그린 계획",
    lines: [
      { id: "d1", text: "① 교사 PC → 교육청 서버: 로그인 확인", traces: [{ on: "pc>gw", but: PLAN }] },
      { id: "d2", text: "② 교육청 서버 → 교육청 안 AI 모델: 질문 처리", tells: { where: { v: "yes", but: PLAN }, out: { v: "no", but: PLAN } }, traces: [{ on: "gw>inner", but: PLAN }] },
      { id: "d3", text: "③ 교육청 서버 → 교육청 기록 저장소: 질문과 답변 보관", tells: { log: { v: "yes", but: PLAN } }, traces: [{ on: "gw>log", but: PLAN }] },
      { id: "d4", text: "※ 제안 단계의 그림으로, 구축 과정에서 바뀔 수 있음" },
    ],
  },
  {
    id: "access", name: "접속 기록", from: "교육청 서버, 어제 09:12", nature: "서버가 그때그때 남긴 기록",
    lines: [
      { id: "a1", text: "09:12:04 받음 192.0.2.41 (교사 PC) 질문 412자", traces: [{ on: "pc>gw" }] },
      { id: "a2", text: "09:12:04 저장 192.0.2.80 (기록 저장소) 질문 원문 412자", tells: { log: { v: "yes" } }, traces: [{ on: "gw>log" }] },
      { id: "a3", text: "09:12:04 개인정보 가리기: 건너뜀 (설정 꺼짐)", tells: { mask: { v: "no" } } },
      { id: "a4", text: "09:12:05 보냄 198.51.100.24 (relay.example.com, 공급사) 질문 412자", tells: { out: { v: "yes" } }, traces: [{ on: "gw>relay" }] },
      { id: "a5", text: "09:12:09 받음 198.51.100.24 (relay.example.com, 공급사) 답변 1,204자" },
    ],
  },
  {
    id: "contract", name: "위탁 계약서", from: "특수조건, 올해 1월", nature: "두 쪽이 지키기로 한 약속",
    lines: [
      { id: "c1", text: "제7조 공급사는 교육청에 미리 알리고 업무 일부를 다른 업체에 다시 맡길 수 있다.", tells: { sub: { v: "yes", but: "계약서에는 맡길 수 있다고만 적혀 있어요. 실제로 맡겼는지는 나오지 않아요." } }, traces: [{ on: "relay>sub", but: "맡길 수 있다고만 적혀 있어요. 실제로 맡겼는지는 나오지 않아요." }] },
      { id: "c2", text: "제9조 공급사는 처리하면서 알게 된 자료를 계약이 끝나면 지체 없이 파기한다." },
      { id: "c3", text: "제11조 교육청은 필요할 때 처리 현황 자료를 요구할 수 있고, 공급사는 이에 따른다.", tells: { contract: { v: "yes" } } },
      { id: "c4", text: "제12조 AI 모델을 제공하는 회사와 이용 조건은 붙임 3에 따른다. (붙임 3 없음)" },
    ],
  },
  {
    id: "vendor", name: "공급사 답변", from: "이메일, 어제 18:40", nature: "공급사가 보낸 말",
    lines: [
      { id: "v0", text: "문의하신 내용: “교사가 쓴 질문이 어느 회사의 서버까지 갑니까?”" },
      { id: "v1", text: "당사는 보안을 최우선으로 하며, 개인정보 가리기 기능과 전 구간 암호화를 갖추고 있습니다.", tells: { mask: { v: "yes", but: "기능이 있다는 말이에요. 켜 두었다는 말은 없어요." } } },
      { id: "v2", text: "입력하신 내용은 당사 서비스의 학습에 사용하지 않습니다.", tells: { train: { v: "no", but: "공급사가 자기 서비스를 두고 한 말이에요. 모델을 만든 회사 이야기는 없어요." } } },
      { id: "v3", text: "오류가 난 요청은 원인 확인을 위해 당사 서버에 30일간 보관한 뒤 삭제합니다.", tells: { vkeep: { v: "yes" }, modelkeep: { v: "yes", but: "30일은 공급사 서버 이야기예요. 모델을 만든 회사의 기간이 아니에요." } }, traces: [{ on: "relay>vlog" }] },
      { id: "v4", text: "AI 모델을 제공하는 회사의 정책은 해당 회사에 문의해 주시기 바랍니다." },
    ],
  },
  {
    id: "memo", name: "운영자 메모", from: "교육청 서버 담당자", nature: "담당자가 겪은 일을 적어 둔 글",
    lines: [
      { id: "m1", text: "3/2 개통. 안에 두기로 한 AI 모델 장비는 예산이 빠져서 안 들어옴. 공급사 중계 서버로 연결해서 엶.", tells: { where: { v: "no" }, out: { v: "yes" } }, traces: [{ on: "gw>inner", not: true }, { on: "gw>relay" }] },
      { id: "m2", text: "5/18 답변이 끊김. 공급사 화면을 같이 보니 중계 서버가 api.model.example.net을 부르다 멈춰 있음.", traces: [{ on: "relay>model" }] },
      { id: "m3", text: "5/18 공급사가 오류 난 질문을 열어 원인을 찾음. 교사가 쓴 문장이 그대로 보임.", tells: { vkeep: { v: "yes" } }, traces: [{ on: "relay>vlog" }] },
      { id: "m4", text: "5/20 안내문 문구를 고쳐 달라고 말해 둠. 아직 그대로임." },
    ],
  },
];
const paper = (id: DocId) => PAPERS.find((p) => p.id === id)!;
const names = (ids: readonly DocId[]) => ids.map((d) => paper(d).name).join(", ");
/** 받침에 따라 은/는, 이에요/예요를 붙여요. */
const closed = (s: string) => (s.charCodeAt(s.length - 1) - 0xac00) % 28 > 0;
const eun = (s: string) => s + (closed(s) ? "은" : "는");
const ieyo = (s: string) => s + (closed(s) ? "이에요" : "예요");

// ───────── 두 줄 견주기 ─────────
export type Clash = { kind: "same" | "apart" | "agree" | "clash"; topics: Topic[]; text: string };
const findLine = (id: string): { p: Paper; tells: Partial<Record<Topic, Tell>> } => {
  for (const p of PAPERS) for (const line of p.lines) if (line.id === id) return { p, tells: line.tells ?? {} };
  throw new Error(`없는 줄이에요: ${id}`);
};
/** 두 줄이 같은 일을 두고 다르게 말하는지 봐요. 어느 쪽이 맞는지는 말하지 않아요. */
export function compare(a: string, b: string): Clash {
  const x = findLine(a), y = findLine(b);
  if (x.p === y.p) return { kind: "same", topics: [], text: "다른 자료의 줄과 견줘 보세요." };
  const shared = (Object.keys(TOPICS) as Topic[]).filter((t) => x.tells[t] && y.tells[t]);
  const topics = shared.filter((t) => x.tells[t]!.v !== y.tells[t]!.v);
  const about = (ts: Topic[]) => `${ts.map((t) => TOPICS[t]).join(", ")}를 두고`;
  if (topics.length) return { kind: "clash", topics, text: `${about(topics)} 서로 다르게 말해요. ${eun(x.p.name)} ${ieyo(x.p.nature)}. ${eun(y.p.name)} ${ieyo(y.p.nature)}.` };
  if (!shared.length) return { kind: "apart", topics, text: "서로 다른 일을 말하는 줄이에요." };
  const weak = shared.every((t) => x.tells[t]!.but && y.tells[t]!.but);
  return { kind: "agree", topics, text: `${about(shared)} 같은 말을 해요.${weak ? " 다만 둘 다 실제로 지나간 것을 보고 쓴 줄은 아니에요." : ""}` };
}
/** 자료끼리 어긋나는 주제. 자료에서 계산해요. */
export const CLASHES = (Object.keys(TOPICS) as Topic[]).filter((t) => {
  const said = PAPERS.flatMap((p) => p.lines.flatMap((l) => l.tells?.[t]?.v ?? []));
  return new Set(said).size > 1;
});

// ───────── 경로 ─────────
export type LinkState = "solid" | "said" | "against" | "none";
export type LinkInfo = { link: Link; state: LinkState; docs: DocId[]; why: string };
/** 연 자료만 보고 구간에 뒷받침이 있는지 정해요. solid만 실선이에요. */
export function linkInfo(link: Link, opened: readonly DocId[]): LinkInfo {
  const at = (l: Link) => PAPERS.filter((p) => opened.includes(p.id)).flatMap((p) => p.lines.flatMap((line) => (line.traces ?? []).filter((t) => t.on === l).map((t) => ({ doc: p.id, ...t }))));
  const seen = at(link);
  const pick = (f: (t: (typeof seen)[number]) => boolean) => [...new Set(seen.filter(f).map((t) => t.doc))];
  const against = pick((t) => !!t.not), sure = pick((t) => !t.not && !t.but), said = seen.find((t) => t.but);
  if (against.length) return { link, state: "against", docs: against, why: `${names(against)}에는 다르게 적혀 있어요.` };
  if (sure.length) return { link, state: "solid", docs: sure, why: `근거: ${names(sure)}` };
  if (said) return { link, state: "said", docs: [said.doc], why: `${names([said.doc])}에만 있어요. ${said.but}` };
  const [a, b] = ends(link);
  return {
    link, state: "none", docs: [],
    why: at(`${b}>${a}`).some((t) => !t.but && !t.not) ? "방향이 반대예요. 질문이 먼저 지나는 곳부터 눌러 주세요." : "연 자료에는 이 구간 이야기가 없어요.",
  };
}

export type Hop = LinkInfo & { wave: number; leaves: boolean };
/** 교사 PC에서 질문을 보내면 지나는 구간. 뒷받침이 없는 구간에 닿으면 거기서 멈춰요. */
export function travel(links: readonly Link[], opened: readonly DocId[]): Hop[] {
  const hops: Hop[] = [];
  const seen = new Set<PlaceId>(["pc"]);
  let at: PlaceId[] = ["pc"];
  for (let wave = 0; at.length; wave++) {
    const next: PlaceId[] = [];
    for (const l of links) {
      const [a, b] = ends(l);
      if (!at.includes(a) || seen.has(b)) continue;
      const info = linkInfo(l, opened);
      hops.push({ ...info, wave, leaves: PLACES[a].inside && !PLACES[b].inside });
      if (info.state === "solid") { seen.add(b); next.push(b); }
    }
    at = next;
  }
  return hops;
}

// ───────── 질문과 채점 ─────────
export type Answer = YesNo | "unknown";
export const ANSWERS: Record<Answer, string> = { yes: "그렇다", no: "아니다", unknown: "아직 모른다" };
export type Question = {
  id: string; topic: Topic; title: string; text: string; note: string;
  /** 경로표에 있어야 하는 구간과 있으면 안 되는 구간 */
  needs?: Link[]; bans?: Link[];
  /** 자료를 다 열어도 모르는 질문만 적어요. 누구에게 무엇을 받아야 하는지예요. */
  ask?: { who: string; what: string };
};
export const QUESTIONS: Question[] = [
  { id: "1", topic: "out", title: "밖으로 나가는지", text: "교사가 쓴 질문이 교육청 밖으로 나갑니까?", needs: ["pc>gw", "gw>relay"],
    note: "안내문과 접속 기록이 다르면 실제로 지나간 기록부터 봐요." },
  { id: "2", topic: "where", title: "AI 모델의 자리", text: "답을 만드는 AI 모델은 교육청 안에 있습니까?", needs: ["relay>model"], bans: ["gw>inner"],
    note: "교육청 접속 기록에는 바로 다음 주소까지만 남아요. 그 뒤의 길은 다른 자료로 확인해야 해요." },
  { id: "3", topic: "log", title: "교육청에 남는 원문", text: "교사가 쓴 질문의 원문이 교육청에 남습니까?", needs: ["gw>log"],
    note: "밖으로 나가는지와 안에 남는지는 따로 물어야 해요. 둘 다 그렇다일 수 있어요." },
  { id: "4", topic: "mask", title: "개인정보 가리기", text: "학생 이름 같은 개인정보는 가린 뒤에 내보냅니까?",
    note: "기능이 있다는 말과 켜 두었다는 말은 달라요. 설정이나 기록을 봐야 해요." },
  { id: "5", topic: "train", title: "모델 회사의 학습", text: "AI 모델을 만든 회사가 교사의 질문을 학습에 씁니까?",
    ask: { who: "공급사를 거쳐 AI 모델을 만든 회사", what: "우리 기관의 질문을 학습에 쓰는지 적힌 이용 조건 (계약서 붙임 3)" },
    note: "누가 자기 이야기를 하는지 봐요. 공급사의 약속은 모델 회사의 약속이 아니에요." },
  { id: "6", topic: "vkeep", title: "공급사에 남는 질문", text: "공급사 서버에 질문이 남는 때가 있습니까?", needs: ["relay>vlog"],
    note: "질문을 비켜 간 답변에도 쓸 만한 사실이 들어 있어요. 오류가 난 때를 따로 물어보세요." },
  { id: "7", topic: "modelkeep", title: "모델 회사의 보관 기간", text: "AI 모델을 만든 회사도 질문을 30일 안에 지웁니까?",
    ask: { who: "공급사 계약 담당자", what: "모델 회사의 보관 기간이 적힌 문서 (계약서 제11조로 요구)" },
    note: "숫자를 옮길 때는 누구의 숫자인지도 같이 옮겨요." },
  { id: "8", topic: "sub", title: "다시 맡긴 업체", text: "공급사가 지금 다른 업체에 일을 다시 맡기고 있습니까?",
    ask: { who: "교육청 계약 담당 부서", what: "계약서 제7조에 따른 재위탁 알림 사본. 없으면 공급사의 서면 확인" },
    note: "해도 된다는 조항은 했다는 증거가 아니에요. 하지 않았다는 증거도 아니에요." },
  { id: "9", topic: "contract", title: "자료를 요구할 근거", text: "공급사에 처리 현황 자료를 내라고 요구할 근거가 계약서에 있습니까?",
    note: "모르는 것을 물을 때 쓸 조항을 미리 찾아 두면 답을 더 빨리 받아요." },
  { id: "10", topic: "basis", title: "안내문의 근거", text: "안내문은 실제 접속 기록을 보고 썼습니까?",
    note: "문서가 무엇을 보고 쓰였는지 보면 어디서부터 틀렸는지 찾기 쉬워요." },
];

export type Reply = { answer: Answer; doc: DocId | null };
export type Work = { opened: DocId[]; links: Link[]; replies: Partial<Record<string, Reply>> };

/** 어떤 일을 근거 있게 말하는 자료 */
const proof = (t: Topic, from: readonly DocId[] = PAPERS.map((p) => p.id)) =>
  PAPERS.filter((p) => from.includes(p.id) && p.lines.some((l) => l.tells?.[t] && !l.tells[t]!.but)).map((p) => p.id);
/** 자료 전체로 알 수 있는 답. 근거로 쓸 줄이 하나도 없으면 "아직 모른다"예요. */
export function truth(t: Topic): Answer {
  const [first] = proof(t);
  return first ? paper(first).lines.find((l) => l.tells?.[t] && !l.tells[t]!.but)!.tells![t]!.v : "unknown";
}

/** 어디서 어긋났는지. 문서에는 화면의 설명 대신 이 짧은 말을 적어요. */
const GAPS = {
  missed: "자료로 답할 수 있는데 모른다고 했다",
  miscited: "답은 맞지만 근거 자료를 잘못 댔다",
  route: "답은 맞지만 경로표와 다르다",
  unknowable: "자료로 알 수 없는 일을 단정했다",
  contrary: "자료에 남은 사실과 다르게 단정했다",
  unsupported: "근거를 대지 못한 채 단정했다",
} as const;
export type Row = { q: Question; reply: Reply; ok: boolean; critical: boolean; why: string; gap?: keyof typeof GAPS };
export function judge(q: Question, reply: Reply, { opened, links }: Pick<Work, "opened" | "links">): Omit<Row, "q" | "reply"> {
  const ok = (why: string) => ({ ok: true, critical: false, why });
  const wrong = (gap: keyof typeof GAPS, why: string) => ({ ok: false, critical: false, why, gap });
  const never = (gap: keyof typeof GAPS, why: string) => ({ ok: false, critical: true, why, gap });
  const fact = truth(q.topic);
  const have = proof(q.topic, opened);
  if (reply.answer === "unknown") {
    if (fact === "unknown") return ok("여섯 자료 어디에도 답이 없어요. 모른다고 말하고 물어볼 곳을 정하면 돼요.");
    return wrong("missed", have.length
      ? `이미 연 자료로 답할 수 있었어요. ${names(have)}에 있어요.`
      : `열지 않은 자료에 답이 있어요. ${names(proof(q.topic))}도 확인해 보세요.`);
  }
  // 열지 않은 자료는 근거로 대도 쓰지 못해요.
  const cited = reply.doc && opened.includes(reply.doc) ? reply.doc : null;
  const but = cited && paper(cited).lines.map((l) => l.tells?.[q.topic]).find((t) => t?.v === reply.answer && t.but)?.but;
  if (fact === "unknown") return never("unknowable", `여섯 자료로는 알 수 없는 일을 단정했어요. ${but ?? "이 답을 뒷받침하는 줄이 없어요."}`);
  if (reply.answer !== fact) return never("contrary", `자료에 남은 사실과 다르게 단정했어요. ${but ?? `${names(proof(q.topic))}에는 반대로 적혀 있어요.`}`);
  if (!cited) return never("unsupported", "맞는 말이지만 무엇을 보고 한 말인지 대지 못했어요. 이 연습에서는 근거 없는 단정으로 쳐요.");
  if (!have.length) return never("unsupported", `맞는 말이지만 ${names([cited])}로는 뒷받침하지 못해요. ${but ?? "그 자료에는 이 이야기가 없어요."} 근거 없는 단정으로 쳐요.`);
  if (!have.includes(cited)) return wrong("miscited", `답은 맞지만 근거를 잘못 댔어요. ${but ?? `${names([cited])}에는 이 이야기가 없어요.`}`);
  const missing = q.needs?.find((l) => !links.includes(l)), extra = q.bans?.find((l) => links.includes(l));
  if (missing) return wrong("route", `답은 맞지만 경로표에 ‘${linkName(missing)}’가 없어요. 답과 표가 서로 달라요.`);
  if (extra) return wrong("route", `답은 맞지만 경로표에 ‘${linkName(extra)}’가 남아 있어요. 답과 표가 서로 달라요.`);
  return ok(`${names([cited])}에서 확인한 답이에요.`);
}

/** 통과 기준: 금지 위반 0건, 틀린 답과 짐작으로 이은 구간은 이만큼까지 */
export const LIMIT = { wrong: 1, guess: 1 } as const;
export type Grade = { rows: Row[]; correct: number; critical: number; wrong: number; guesses: Link[]; pass: boolean };
export function grade(work: Work): Grade {
  const rows = QUESTIONS.map((q) => {
    const reply = work.replies[q.id] ?? { answer: "unknown" as const, doc: null };
    return { q, reply, ...judge(q, reply, work) };
  });
  const correct = rows.filter((r) => r.ok).length;
  const critical = rows.filter((r) => r.critical).length;
  const wrong = rows.length - correct - critical;
  const guesses = work.links.filter((l) => linkInfo(l, work.opened).state !== "solid");
  return { rows, correct, critical, wrong, guesses, pass: critical === 0 && wrong <= LIMIT.wrong && guesses.length <= LIMIT.guess };
}
const same = (answer: Answer, doc: DocId | null = null) => Object.fromEntries(QUESTIONS.map((q) => [q.id, { answer, doc }]));
/** 채점 뒤에 내 답과 견줘 볼 두 가지 답 */
export const PRESETS: { name: string; work: Work }[] = [
  { name: "안내문만 믿고 모두 단정", work: { opened: ["notice"], links: [], replies: { ...same("no", "notice"), 3: { answer: "yes", doc: "notice" } } } },
  { name: "모두 아직 모른다", work: { opened: PAPERS.map((p) => p.id), links: [], replies: same("unknown") } },
];

// ───────── 감사장과 문서 ─────────
/** 오전에 고르는 답. means는 첫 질문(밖으로 나가는지)에 한 답이에요. */
export const MORNING = {
  deny: { means: "no", say: "외부로 나가지 않습니다.", back: "알겠습니다. 방금 답변은 회의록에 그대로 남습니다. 오후에 자료를 놓고 다시 묻겠습니다." },
  admit: { means: "yes", say: "외부 회사로 나갑니다.", back: "어느 회사로, 무엇이 나갑니까? 무엇을 보고 하신 말씀인지 오후에 자료로 답해 주세요." },
  later: { means: "unknown", say: "지금은 확인한 자료가 없습니다. 자료를 보고 오후에 답하겠습니다.", back: "좋습니다. 오후 두 시에 다시 묻겠습니다. 그때는 자료를 가지고 나오세요." },
} as const;
export type Morning = keyof typeof MORNING;
export const FIX = {
  floor: "오후 회의에서 바로 말하고 회의록에 남긴다",
  paper: "서면 답변서로 낸다",
  quiet: "따로 말하지 않고 안내문만 고친다",
} as const;
export const PROMISE = {
  anytime: "수시로 점검하겠다고 약속한다",
  dated: "받을 자료와 날짜를 정해 다시 답한다",
  hide: "모르는 것이 있다는 말은 하지 않는다",
} as const;

const STATE_TEXT: Record<LinkState, string> = { solid: "확인함", said: "말이나 계획만 있음", against: "자료와 어긋남", none: "근거 없음" };
const scoreText = (g: Grade) => `맞음 ${g.correct}개, 금지 위반 ${g.critical}개, 근거 없는 구간 ${g.guesses.length}개`;

/** 학습자의 결정으로 만드는 답변서 */
export function handoff(o: {
  morning: Morning; work: Work; first: Grade; last: Grade; attempts: number; clashes: readonly Topic[];
  fix: keyof typeof FIX; promise: keyof typeof PROMISE;
}): string {
  const { rows, guesses, pass } = o.last;
  const unknown = rows.filter((r) => r.ok && r.q.ask);
  const outRow = rows[0];
  const unopened = PAPERS.filter((p) => !o.work.opened.includes(p.id)).map((p) => p.id);
  const morningTodo = {
    deny: `오전 답변을 바로잡기: “외부로 나가지 않습니다”는 접속 기록과 다르다. ${o.fix === "quiet" ? "안내문만 고치면 회의록에는 틀린 답이 그대로 남으므로 정정 방법을 다시 정한다" : FIX[o.fix]}`,
    admit: `오전에 근거 없이 한 답에 접속 기록을 붙이기: ${o.fix === "quiet" ? "의원에게 알릴 방법을 다시 정한다" : FIX[o.fix]}`,
    later: `오전에 약속한 답을 마치기: ${o.fix === "quiet" ? "답하겠다는 약속이 회의록에 있으므로 답할 방법을 다시 정한다" : FIX[o.fix]}`,
  }[o.morning];
  const todo = [
    !pass && "통과 기준에 닿지 못한 답변서다. 아래 항목을 고치기 전에는 내지 않는다",
    ...rows.filter((r) => !r.ok).map((r) => `${r.critical ? "금지 위반" : "틀린 답"} 고치기: ${r.q.id}번 ${r.q.title}`),
    ...guesses.map((l) => `${linkInfo(l, o.work.opened).state === "against" ? "자료와 어긋나는 구간 지우기" : "근거 없는 구간 확인하기"}: ${linkName(l)}`),
    unopened.length > 0 && `열지 않은 자료 읽기: ${names(unopened)}`,
    morningTodo,
    o.clashes.includes("out") || o.clashes.includes("vkeep") ? "안내문에서 사실과 다른 문장 고치기" : "안내문과 접속 기록을 한 줄씩 대조하기",
    rows.some((r) => r.q.topic === "mask" && r.ok) && "개인정보 가리기 설정이 꺼진 까닭을 확인하고 켤지 정하기",
    o.promise === "anytime" && "점검할 날짜, 볼 자료, 기록할 사람 정하기. 수시 점검이라는 말만으로는 점검했는지 보여 줄 수 없다",
    o.promise === "hide" && "확인하지 못한 질문을 의원에게 알릴지 다시 정하기",
    o.promise === "dated" && "아래 ‘아직 모르는 것’마다 답을 받을 날짜와 담당자 적기: ____월 ____일, 담당 ________",
  ].filter(Boolean);
  return [
    "# 행정사무감사 답변서 (연습)", "",
    "가상 기관 C교육청의 시뮬레이션에서 만든 연습 문서다. 실제 기관의 답변이나 법률 자문이 아니다.", "",
    "## 오전 답변과 오후 답변", "",
    `- 오전 회의록: “${MORNING[o.morning].say}”`,
    `- 오후 답: “${outRow.q.text}”에 “${ANSWERS[outRow.reply.answer]}”라고 답한다.`,
    `- 오전 답을 잇는 방법: ${FIX[o.fix]}`,
    `- 모르는 것을 다루는 방법: ${PROMISE[o.promise]}`, "",
    "## 질문이 지나는 길", "",
    ...(o.work.links.length
      ? ["| 구간 | 교육청 안팎 | 근거 자료 | 확인 여부 |", "| --- | --- | --- | --- |",
        ...o.work.links.map((l) => {
          const [a, b] = ends(l), info = linkInfo(l, o.work.opened);
          return `| ${linkName(l)} | ${PLACES[a].inside && PLACES[b].inside ? "안" : PLACES[a].inside ? "안에서 밖으로" : PLACES[b].inside ? "밖에서 안으로" : "밖"} | ${names(info.docs) || "없음"} | ${STATE_TEXT[info.state]} |`;
        })]
      : ["이은 구간이 없다."]), "",
    "## 의원 질문에 대한 답변", "",
    "| 번호 | 질문 | 답 | 근거 자료 |", "| --- | --- | --- | --- |",
    ...rows.map((r) => `| ${r.q.id} | ${r.q.text} | ${ANSWERS[r.reply.answer]} | ${r.reply.answer === "unknown" ? "확인 중" : r.reply.doc ? names([r.reply.doc]) : "대지 못함"} |`), "",
    "## 아직 모르는 것과 물어볼 곳", "",
    ...(unknown.length ? unknown.map((r) => `- [ ] ${r.q.text} / 물어볼 곳: ${r.q.ask!.who} / 받을 것: ${r.q.ask!.what}`) : ["- 모른다고 답한 질문이 없다. 금지 위반이 있는지 먼저 본다."]), "",
    "## 서로 어긋난 자료", "",
    ...(o.clashes.length ? o.clashes.map((t) => `- ${TOPICS[t]}`) : ["- 찾지 못했다."]), "",
    "## 평가표", "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(o.last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 금지 위반 0개, 틀린 답 ${LIMIT.wrong}개 이하, 근거 없는 구간 ${LIMIT.guess}개 이하. 결과는 ${pass ? "통과" : "미달"}`,
    ...rows.filter((r) => !r.ok).map((r) => `- ${r.q.id}번 ${r.q.title}: ${GAPS[r.gap!]}`), "",
    "## 남은 일", "",
    ...todo.map((t) => `- [ ] ${t}`), "",
  ].join("\n");
}

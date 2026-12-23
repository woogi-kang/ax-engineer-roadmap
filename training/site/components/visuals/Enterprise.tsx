"use client";

import { useState } from "react";
import { Cloud, FileSearch, HardDrive, Logs, Server, TriangleAlert } from "lucide-react";
import s from "./Enterprise.module.css";

const lanes = [
  { input: "질문과 발췌문", source: FileSearch, local: "사내 모델", inside: Server, external: "외부 API", outside: Cloud },
  { input: "오류 기록", source: TriangleAlert, local: "내부 로그", inside: HardDrive, external: "외부 분석", outside: Logs },
];

function Route({ index, outside, setOutside }: { index: number; outside: boolean; setOutside: (out: boolean) => void }) {
  const lane = lanes[index];
  return (
    <div className={s.lane} role="group" aria-label={lane.input + " 목적지"} data-outside={outside}>
      <div className={s.source}><lane.source aria-hidden="true" size={21} />{lane.input}</div>
      <div className={s.route}>
        <button type="button" aria-pressed={!outside} onClick={() => setOutside(false)}>
          <lane.inside aria-hidden="true" size={19}/>{lane.local}
        </button>
        <button type="button" aria-pressed={outside} onClick={() => setOutside(true)}>
          <lane.outside aria-hidden="true" size={19}/>{lane.external}
        </button>
        <svg key={String(outside)} className={s.wire} viewBox="0 0 200 42" preserveAspectRatio="none" aria-hidden="true">
          <path d={outside ? "M50 0 V7 Q50 21 66 21 H134 Q150 21 150 35 V41" : "M50 0 V41"} />
        </svg>
      </div>
    </div>
  );
}

// labs/09-enterprise-security/solution/security_gateway.py의 PII_PATTERNS와 같은 순서, 같은 정규식이에요.
const piiPatterns: [string, RegExp][] = [
  ["RRN", /(?<![A-Za-z0-9-])\d{6}-[1-8]\d{6}(?![A-Za-z0-9-])/g],
  ["CARD", /(?<![A-Za-z0-9-])(?:\d{4}[-\s]\d{4}[-\s]\d{4}[-\s]\d{4}|\d{16})(?![A-Za-z0-9-])/g],
  ["PHONE", /(?<![A-Za-z0-9-])01[016789][-\s]?\d{3,4}[-\s]?\d{4}(?![A-Za-z0-9-])/g],
  ["EMAIL", /(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z])/g],
  ["ACCOUNT", /(?<![A-Za-z0-9-])\d{3,6}-\d{2,6}-\d{3,7}(?:-\d{1,3})?(?![A-Za-z0-9-])/g],
];

function redact(text: string) {
  let count = 0;
  const out = piiPatterns.reduce((current, [type, pattern]) => current.replace(pattern, (found) => {
    const digits = found.replace(/\D/g, "").length;
    if (type === "ACCOUNT" && (digits < 10 || digits > 15)) return found;
    count += 1;
    return `[REDACTED_${type}]`;
  }), text);
  return { out, count };
}

const samples = [
  { label: "하이픈 있는 주민번호", text: "주민번호 900101-1234567" },
  { label: "하이픈 없는 주민번호", text: "주민번호 9001011234567" },
  { label: "+82로 적은 전화번호", text: "연락처 +82 10-9876-5432" },
  { label: "점으로 적은 전화번호", text: "연락처 010.9876.5432" },
  { label: "이름과 주소", text: "김민수, 서울시 강남구" },
];

function PiiFilter() {
  const [text, setText] = useState(samples[0].text);
  const { out, count } = redact(text);
  return (
    <div className={s.filter}>
      <strong>마스킹 필터에 직접 넣어 보세요</strong>
      <p>가려질지 먼저 예상한 다음 예시를 누르거나 글자를 고쳐요.</p>
      <div className={s.samples} role="group" aria-label="넣어 볼 예시">
        {samples.map((sample) => (
          <button type="button" key={sample.label} aria-pressed={text === sample.text} onClick={() => setText(sample.text)}>
            {sample.label}
          </button>
        ))}
      </div>
      <label className={s.field}>
        <span>필터에 넣을 글자 (가짜 값만 넣어요)</span>
        <input value={text} maxLength={120} autoComplete="off" spellCheck={false} onChange={(e) => setText(e.target.value)} />
      </label>
      <div className={s.passed} data-masked={count > 0} role="status" aria-atomic="true">
        <strong>{count > 0 ? `${count}건을 가렸어요` : "가린 것이 없어요. 그대로 넘어가요"}</strong>
        <span>모델로 넘어가는 글자: <code>{out || "(비어 있음)"}</code></span>
      </div>
      <small>랩 09의 정규식 다섯 개로 이 브라우저 안에서 계산해요. 넣은 글자는 어디에도 보내지 않아요.</small>
    </div>
  );
}

export default function Enterprise() {
  const [api, setApi] = useState(false);
  const [externalLog, setExternalLog] = useState(true);
  const count = Number(api) + Number(externalLog);

  return (
    <div className={s.lab}>
      <div className={s.map}>
        <div className={s.zones}><b>사내망</b><b>외부망</b></div>
        <Route index={0} outside={api} setOutside={setApi}/>
        <Route index={1} outside={externalLog} setOutside={setExternalLog}/>
      </div>
      <div className={s.diagnosis} role="status" aria-atomic="true">
        <strong className={count ? s.warning : undefined}>
          {count ? `외부로 나가는 경로 ${count}곳 · 정책 위반` : "외부 전송 없음 · 두 경로 모두 사내 처리"}
        </strong>
        <span>{api ? "외부 API가 질문과 발췌문을 받아요." : "질문과 발췌문은 사내 모델이 읽어요."}</span>
        <span>{externalLog ? "오류가 나면 질문과 발췌문이 담긴 기록이 외부 분석 도구로 나가요." : "내부에는 요청 번호와 처리 결과 등 운영에 필요한 기록만 남겨요."}</span>
      </div>
      <PiiFilter />
    </div>
  );
}

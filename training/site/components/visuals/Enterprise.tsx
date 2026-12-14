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

export default function Enterprise() {
  const [api, setApi] = useState(false);
  const [externalLog, setExternalLog] = useState(true);
  const [includeQuestion, setIncludeQuestion] = useState(false);
  const count = Number(api) + Number(externalLog);

  return (
    <div className={s.lab}>
      <div className={s.map}>
        <div className={s.zones}><b>사내망</b><b>외부망</b></div>
        <Route index={0} outside={api} setOutside={setApi}/>
        <Route index={1} outside={externalLog} setOutside={setExternalLog}/>
      </div>
      <div className={s.diagnosis}>
        <label>
          <input type="checkbox" checked={includeQuestion} onChange={event => setIncludeQuestion(event.target.checked)} />
          {" "}오류 기록에 질문 원문도 남기기
        </label>
        <div role="status" aria-atomic="true" className={s.diagnosis}>
          <strong className={count ? s.warning : undefined}>
            {count ? `외부 전송 경로 ${count}곳 · 정책 위반` : "외부 전송 없음 · 두 경로 모두 사내 처리"}
          </strong>
          <span>권한 확인에 성공하면 {api ? "외부 API" : "사내 모델"}에 질문과 발췌문을 보내요.</span>
          <span>권한 확인에 실패하면 모델 호출을 멈추고 {externalLog ? "외부 분석 도구" : "내부 로그"}에 오류를 기록해요.</span>
          <code>2026-07-02T09:15:00+09:00 Q-104 policy-v3 HOLD{includeQuestion && " 정산 예외 처리"}</code>
          {includeQuestion
            ? <strong className={s.warning}>기록 규칙 위반 · 내부 로그에도 질문 원문을 남기면 안 돼요.</strong>
            : <span>{externalLog ? "원문을 빼도 처리 기록은 외부로 보낼 수 없어요." : "내부 로그에 질문 원문을 남기지 않았어요."}</span>}
        </div>
      </div>
    </div>
  );
}

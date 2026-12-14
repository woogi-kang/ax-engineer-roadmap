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
    </div>
  );
}

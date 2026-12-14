"use client";

import { useState } from "react";
import { Monitor, Server, X } from "lucide-react";
import styles from "./Workflow.module.css";

const actions = ["결과 조회", "같은 번호로 재시도", "새 번호로 재시도"] as const;

function Arrow({ label, back = false, lost = false }: { label: string; back?: boolean; lost?: boolean }) {
  return (
    <div className={styles.arrow} data-back={back} data-lost={lost}>
      <span>{label}</span>
      <i aria-hidden="true">{lost && <X />}</i>
    </div>
  );
}

export default function Workflow() {
  const [action, setAction] = useState<(typeof actions)[number]>("결과 조회");
  const [deduplicate, setDeduplicate] = useState(true);
  const [outage, setOutage] = useState(false);
  const lookup = action === "결과 조회";
  const newKey = action === "새 번호로 재시도";
  const pending = lookup && outage;
  const duplicate = !lookup && (newKey || !deduplicate);
  const nextRequest = lookup ? "조회 K1" : newKey ? "접수 K2" : "접수 K1";
  const explanation = pending
    ? "첫 조회 후 5초 뒤에 한 번, 다시 15초 뒤에 한 번 더 조회했어요. 총 3번 모두 실패했어요. K1과 마지막 조회 시각을 담당자에게 넘겨요. 재접수는 보류해요."
    : lookup
      ? "K1의 결과만 읽었어요. 새 접수를 만들지 않고 B-71을 확인했어요."
      : newKey
        ? "서버는 K2를 별개의 요청으로 받아요. 같은 상품에 접수 번호가 두 개 생겼어요."
        : deduplicate
          ? "서버가 K1을 기억하고 있어요. 다시 접수하지 않고 기존 번호 B-71을 돌려줘요."
          : "서버가 중복을 검사하지 않아서 같은 K1을 보내도 B-72가 추가돼요.";

  return (
    <div className={styles.visual}>
      <div className={styles.actions} role="group" aria-label="시간 초과 후 할 일">
        {actions.map((name) => (
          <button type="button" key={name} aria-pressed={action === name} onClick={() => setAction(name)}>
            {name}
          </button>
        ))}
      </div>
      {lookup ? (
        <label key="timeout" className={styles.check}>
          <input type="checkbox" checked={outage}
            onChange={(event) => setOutage(event.target.checked)} />
          점검 중이라 조회도 계속 실패해요
        </label>
      ) : (
        <label key="deduplication" className={styles.check}>
          <input type="checkbox" checked={deduplicate}
            onChange={(event) => setDeduplicate(event.target.checked)} />
          서버가 같은 동작 번호의 중복 접수를 막아요
        </label>
      )}
      <div className={styles.head} aria-hidden="true">
        <span><Monitor />상담 화면</span>
        <span><Server />접수 서버</span>
      </div>
      <div className={styles.lanes} aria-hidden="true">
        <Arrow label="접수 K1" />
        <Arrow label="B-71 응답 끊김" lost back />
        <div className={styles.state}>결과 미확인</div>
        <div key={action + String(duplicate) + String(pending)} className={styles.followup} data-duplicate={duplicate}>
          <Arrow label={nextRequest} />
          {pending ? (
            <>
              <Arrow label="조회 응답 없음" lost back />
              <Arrow label="5초 뒤 K1 재조회" />
              <Arrow label="응답 없음" lost back />
              <Arrow label="다시 15초 뒤 K1 재조회" />
              <Arrow label="응답 없음" lost back />
            </>
          ) : <Arrow label={duplicate ? "새 접수 B-72" : "기존 접수 B-71"} back />}
        </div>
      </div>
      <div className={styles.result} role="status" aria-atomic="true">
        <strong data-duplicate={duplicate}>
          {pending ? "결과 미확인 · 담당자에게 인계" : duplicate ? "중복 접수 2건 · B-71, B-72" : "접수 1건 · B-71"}
        </strong>
        {explanation}
      </div>
    </div>
  );
}

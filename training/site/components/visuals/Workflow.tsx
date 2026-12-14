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
  const [action, setAction] = useState<(typeof actions)[number]>("새 번호로 재시도");
  const [deduplicate, setDeduplicate] = useState(true);
  const lookup = action === "결과 조회";
  const newKey = action === "새 번호로 재시도";
  const duplicate = !lookup && (newKey || !deduplicate);
  const nextRequest = lookup ? "조회 K1" : newKey ? "접수 K2" : "접수 K1";
  const explanation = lookup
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
      <label className={styles.check}>
        <input type="checkbox" checked={deduplicate}
          onChange={(event) => setDeduplicate(event.target.checked)} />
        서버가 같은 동작 번호의 중복 접수를 막아요
      </label>
      <div className={styles.head} aria-hidden="true">
        <span><Monitor />상담 화면</span>
        <span><Server />접수 서버</span>
      </div>
      <div className={styles.lanes} aria-hidden="true">
        <Arrow label="접수 K1" />
        <Arrow label="B-71 응답 끊김" lost back />
        <div className={styles.state}>결과 미확인</div>
        <div key={action + String(deduplicate)} className={styles.followup} data-duplicate={duplicate}>
          <Arrow label={nextRequest} />
          <Arrow label={duplicate ? "새 접수 B-72" : "기존 접수 B-71"} back />
        </div>
      </div>
      <div className={styles.result} role="status" aria-atomic="true">
        <strong data-duplicate={duplicate}>
          {duplicate ? "중복 접수 2건 · B-71, B-72" : "접수 1건 · B-71"}
        </strong>
        {explanation}
      </div>
    </div>
  );
}

"use client";

import { useState } from "react";
import styles from "./Models.module.css";

const candidates = ["A", "B", "C"];
const cases = [
  {
    id: "R08", expected: "안내", predictions: ["안내", "안내", "검토"],
    context: "사이즈가 안 맞네요. ", clue: "앱 어디에서 반품을 시작하죠?",
    why: "신청 경로만 물었어요. C는 도움말로 끝날 문의를 직원에게 넘겼어요.",
  },
  {
    id: "R09", expected: "검토", predictions: ["안내", "검토", "검토"],
    context: "반품 신청 방법은 알아요. ", clue: "대신 접수해 주세요.",
    why: "A는 대리 접수 요청을 놓쳤어요. 안내문만 받은 고객은 다시 연락해야 해요.",
  },
  {
    id: "R14", expected: "검토", predictions: ["검토", "검토", "검토"],
    context: "반품 메뉴가 안 보여요. ", clue: "직접 처리해 주실래요?",
    why: "메뉴를 언급했지만 처리를 요청했어요. 세 모델 모두 담당자에게 넘겼어요.",
  },
  {
    id: "R15", expected: "안내", predictions: ["안내", "검토", "검토"],
    context: "반품하는 법만 알려주세요. ", clue: "제가 신청할게요.",
    why: "고객이 직접 신청할 거예요. B와 C는 직원이 읽어야 할 문의를 한 건씩 늘렸어요.",
  },
];

export default function Models() {
  const [active, setActive] = useState(1);
  const selected = cases[active];
  return (
    <div className={styles.comparison}>
      <p className={styles.hint}>문의 한 줄을 눌러 가상 모델의 오답(×)을 살펴보세요.</p>
      <table className={styles.matrix}>
        <caption className="sr-only">반품 문의별 정답과 가상 모델 세 개의 분류 결과</caption>
        <thead>
          <tr>
            <th scope="col">문의</th>
            <th scope="col">정답</th>
            {candidates.map(name => <th key={name} scope="col">모델 {name}</th>)}
          </tr>
        </thead>
        <tbody>
          {cases.map((item, index) => (
            <tr key={item.id} className={index === active ? styles.active : undefined}>
              <th scope="row">
                <button type="button" aria-pressed={index === active} onClick={() => setActive(index)}>
                  {item.id}<span className="sr-only"> 문의 살펴보기</span>
                </button>
              </th>
              <td><strong>{item.expected}</strong></td>
              {item.predictions.map((label, i) => (
                <td key={candidates[i]}>
                  {label === item.expected ? label :
                    <span className={styles.error}>{label}<span aria-hidden="true"> ×</span><span className="sr-only"> 오답</span></span>}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <th scope="row" colSpan={2}>정답률</th>
            {candidates.map((name, i) =>
              <td key={name}>{cases.filter(item => item.predictions[i] === item.expected).length / cases.length * 100}%</td>
            )}
          </tr>
        </tfoot>
      </table>
      <div className={styles.explain} role="status" aria-atomic="true">
        <p><span className="sr-only">{selected.id} 문의. </span>{selected.context}<strong>{selected.clue}</strong></p>
        <p>{selected.why}</p>
      </div>
    </div>
  );
}

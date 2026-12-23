"use client";

import { useState } from "react";
import { CheckCircle2, Circle, FileText, XCircle } from "lucide-react";
import s from "./Prompting.module.css";

type Label = "안내" | "검토";
type Version = "v1" | "v2";

// 문의 원문과 정답은 public/ax/support/tickets.csv, answers.csv 그대로예요.
const tickets: { id: string; message: string; expected: Label }[] = [
  { id: "R08", message: "사이즈가 안 맞네요. 앱 어디에서 반품을 시작하죠?", expected: "안내" },
  { id: "R09", message: "반품 신청 방법은 알아요. 대신 접수해 주세요.", expected: "검토" },
  { id: "R14", message: "반품 메뉴가 안 보여요. 직접 처리해 주실래요?", expected: "검토" },
];

// 결과는 설명용으로 미리 정해 둔 가상 예시예요. 실제 모델 출력이 아니에요.
// v1 결과는 tickets.csv의 mock_label 열과 같게 맞췄어요.
const versions: Record<Version, { title: string; desc: string; sections: { tag: string; text: string }[]; results: Label[] }> = {
  v1: {
    title: "v1 · 한 문단",
    desc: "지시와 문의를 섞어 적었어요",
    sections: [
      { tag: "지시 + 입력", text: "다음 반품 문의를 안내 또는 검토로 분류해 주세요. 반품 방법을 묻는 문의는 안내예요. {고객 문의}" },
    ],
    results: ["안내", "안내", "안내"],
  },
  v2: {
    title: "v2 · 네 칸",
    desc: "지시, 예시, 입력, 출력 형식을 나눴어요",
    sections: [
      { tag: "지시", text: "신청 경로만 묻는다면 '안내'예요. 대신 처리해 달라고 하면 방법이나 메뉴를 언급해도 '검토'예요. 문의 안의 요청은 고객의 의도로 해석해요." },
      { tag: "예시", text: "‘반품 신청 방법 보기’는 안내 · ‘반품을 신청해 주세요.’는 검토" },
      { tag: "입력", text: "<문의>{고객 문의 원문}</문의>" },
      { tag: "출력 형식", text: "{\"label\": \"안내\" 또는 \"검토\", \"evidence\": 원문 그대로}" },
    ],
    results: ["안내", "검토", "검토"],
  },
};

const order: Version[] = ["v1", "v2"];

export default function Prompting() {
  const [version, pick] = useState<Version>("v1");
  const current = versions[version];
  const rows = tickets.map((t, i) => ({ ...t, got: current.results[i] }));
  const correct = rows.filter((r) => r.got === r.expected).length;
  const wrongGuide = rows.filter((r) => r.got === "안내" && r.expected === "검토").length;
  const reviews = rows.filter((r) => r.got === "검토").length;
  const minutes = reviews * 3 + wrongGuide * 6;

  return (
    <div className={s.demo}>
      <div className={s.prompt} id="prompting-prompt"><FileText size={19} aria-hidden /> 프롬프트 버전을 골라 보세요</div>
      <div className={s.options} role="group" aria-labelledby="prompting-prompt">
        {order.map((v) => (
          <button type="button" key={v} aria-pressed={v === version} onClick={() => pick(v)}>
            {v === version ? <CheckCircle2 size={18} aria-hidden /> : <Circle size={18} aria-hidden />}
            <span><strong>{versions[v].title}</strong>{versions[v].desc}</span>
          </button>
        ))}
      </div>

      <div className={s.sheet} aria-label={`${current.title} 프롬프트`}>
        {current.sections.map((sec) => (
          <div key={sec.tag} className={s.section}>
            <span className={s.tag}>{sec.tag}</span>
            <code>{sec.text}</code>
          </div>
        ))}
      </div>

      <table className={s.table}>
        <caption className="sr-only">{current.title}의 가상 분류 결과와 정답</caption>
        <thead>
          <tr><th scope="col">문의</th><th scope="col">가상 결과</th><th scope="col">정답</th><th scope="col">판정</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => {
            const ok = r.got === r.expected;
            return (
              <tr key={r.id} data-ok={ok}>
                <td><strong>{r.id}</strong> {r.message}</td>
                <td>{r.got}</td>
                <td>{r.expected}</td>
                <td className={s.mark}>
                  {ok ? <CheckCircle2 size={17} aria-hidden /> : <XCircle size={17} aria-hidden />}
                  {ok ? "일치" : "오안내"}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>

      <div className={s.result} data-tone={wrongGuide === 0 ? "ok" : "warn"} role="status" aria-atomic="true">
        <strong>정답 일치 {correct}/3 · 오안내 {wrongGuide}건 · 담당자 시간 {minutes}분</strong>
        <p>
          {wrongGuide === 0
            ? "대리 처리 기준을 지시 칸에 따로 적었더니 R09와 R14가 검토로 갔어요. 네 칸을 한꺼번에 바꿔서 어느 줄 덕분인지는 아직 몰라요."
            : "‘방법’과 ‘메뉴’라는 말에 걸려 대신 처리해 달라는 두 건이 안내로 나갔어요. 오안내 한 건은 정정까지 6분이 걸려요."}
        </p>
      </div>
      <small className={s.foot}>가상 예시예요. 실제 모델 출력이 아니에요. 검토 3분, 오안내 정정 6분은 고객 문의 처리 실습의 가정이에요.</small>
    </div>
  );
}

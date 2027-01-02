"use client";

import { useMemo, useState } from "react";
import { Check, CircleCheck, Lock, Scale, TriangleAlert, X } from "lucide-react";
import Fold from "./ax/Fold";
import { Field, labStyles } from "./ax/controls";
import styles from "./AxDocOpsWorkbench.module.css";

type Role = "staff" | "legal" | "exec";
type ReportStatus = "NONE" | "DRAFT" | "APPROVED" | "REJECTED";

type Finding = {
  level: "위험" | "주의" | "정상" | "참고";
  title: string;
  detail: string;
  citation: string;
};

const ROLES: { id: Role; label: string }[] = [
  { id: "staff", label: "실무자" },
  { id: "legal", label: "법무팀" },
  { id: "exec", label: "임원" },
];

// 회사와 사업자등록번호는 지어낸 예시예요. 번호는 검증 숫자가 맞지 않아 실제 사업자와 겹치지 않아요.
const VENDORS = [
  { bizNo: "314-86-54320", name: "(주)구일엔지니어링", status: "폐업자", active: false, note: "2025-11-30 폐업 · 계약 보류 대상" },
  { bizNo: "120-81-98765", name: "(주)세움데이터", status: "휴업자", active: false, note: "휴업 상태 · 계약 전 소명 필요" },
  { bizNo: "211-88-12345", name: "(주)한빛시스템즈", status: "계속사업자", active: true, note: "부가가치세 일반과세자 · 정상" },
];

const ORDER = ["위험", "주의", "정상", "참고"];

/** 시방서, 회사 기준, 협력사를 견준 결과. canSeeLegalPolicy가 거짓이면 회사 기준은 빼고 만들어요 */
function reviewOf(canSeeLegalPolicy: boolean, useV21: boolean, vendor: (typeof VENDORS)[number]) {
  const specVersion = useV21 ? "v2.1" : "v2.0";
  const specRate = useV21 ? 0.09 : 0.15;
  const excludedSuperseded = useV21 ? 2 : 1;
  const excludedAcl = canSeeLegalPolicy ? 0 : 1;

  // 서버의 인용과 같은 조항 번호예요. v2.0은 제3조, 테스트가 올리는 v2.1은 제1조에 지체상금률이 있어요.
  const specClause = useV21 ? "C01" : "C03";
  const specCite = `[시방서 ${specVersion} · ${specClause}]`;
  const policyCite = "[사내 계약 기준 v1.0 · C03]";

  const findings: Finding[] = [];

  if (!canSeeLegalPolicy) {
    findings.push({
      level: "참고",
      title: `사내 규정 대조 보류 (권한 없는 문서 ${excludedAcl}건)`,
      detail: `최신 시방서(${specVersion}, 지체상금률 하루 ${specRate.toFixed(2)}%)만 보여요. 사내 계약 기준은 법무팀과 임원만 볼 수 있어서 상한과 비교하지 못했어요. 역할을 법무팀이나 임원으로 바꿔서 확인해요.`,
      citation: specCite,
    });
  } else if (specRate > 0.1) {
    findings.push({
      level: "위험",
      title: `계약 리스크 · 지체상금률 초과 (${specRate.toFixed(2)}% > 0.10%)`,
      detail: `최신 시방서(${specVersion}) 조건이 사내 허용 상한(하루 0.10%)을 넘어요. 발주처(일을 맡긴 기관)에 질문하거나 임원의 예외 승인을 받아야 해요.`,
      citation: `${specCite} · ${policyCite}`,
    });
  } else {
    findings.push({
      level: "정상",
      title: `계약 기준 충족 (${specRate.toFixed(2)}% ≤ 0.10%)`,
      detail: `고친 시방서(${specVersion})의 지체상금률이 사내 허용 상한(하루 0.10%) 안이에요. 이 항목은 예외 승인을 받지 않아도 돼요.`,
      citation: `${specCite} · ${policyCite}`,
    });
  }

  findings.push({
    level: vendor.active ? "정상" : "위험",
    title: `국세청 협력사 검증 · ${vendor.name} (${vendor.status})`,
    detail: `${vendor.bizNo} — ${vendor.note}`,
    citation: `[국세청 사업자상태조회 ${vendor.bizNo}]`,
  });

  findings.push({
    level: "주의",
    title: "법제처 관련 법령 · 국가계약법 시행규칙 제75조",
    detail: "용역 계약의 지체상금률은 하루 0.125%가 기준이에요. 특수조건으로 더 높게 정했다면 그렇게 정한 근거를 확인해야 해요. 2026-12-22에 확인해 저장해 둔 내용이에요.",
    citation: "[법제처 국가계약법 시행규칙 제75조 · 시행 2026-12-10]",
  });

  findings.push({
    level: "참고",
    title: "나라장터 공고 · 기업마당 AX 바우처 · PMS 이력 연계",
    detail: canSeeLegalPolicy
      ? "배정예산 4.8억원(나라장터) · NIPA AX 바우처 최대 2억원(기업마당) · PMS 과거 스캔 PDF 지연 및 폐업 협력사 이력 2건 확인."
      : "배정예산 4.8억원(나라장터) · NIPA AX 바우처 최대 2억원(기업마당) · PMS 과거 스캔 PDF 지연 이력 1건 확인.",
    citation: "[나라장터 20260415001-00] · [기업마당 PBLN_2026_000142] · [PMS PRJ-2025-04]",
  });

  const riskCount = findings.filter((f) => f.level === "위험").length;
  return { findings, riskCount, excludedSuperseded, excludedAcl, specVersion, specRate };
}

/** 초안은 만들 때의 시방서와 협력사로 남아요. 나중에 화면 값을 바꿔도 승인할 내용은 그대로예요 */
type Draft = { by: Role; useV21: boolean; vendor: (typeof VENDORS)[number]; ask: boolean };

export default function AxDocOpsWorkbench() {
  const [role, setRole] = useState<Role>("legal");
  const [vendorBizNo, setVendorBizNo] = useState<string>("211-88-12345");
  const [useV21, setUseV21] = useState<boolean>(false);
  const [reportStatus, setReportStatus] = useState<ReportStatus>("NONE");
  const [approver, setApprover] = useState<string>("");
  const [draft, setDraft] = useState<Draft | null>(null);
  const [asked, setAsked] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string>("");
  const [audits, setAudits] = useState<string[]>([
    "[system] 시방서 v1.0(구버전 제외) → v2.0(최신본), 법무 기준 v1.0(legal/exec 전용) 인덱싱",
  ]);

  const vendor = useMemo(
    () => VENDORS.find((v) => v.bizNo === vendorBizNo) ?? VENDORS[0],
    [vendorBizNo],
  );

  const review = useMemo(() => reviewOf(role !== "staff", useV21, vendor), [role, useV21, vendor]);

  const log = (entry: string) => setAudits((prev) => [entry, ...prev.slice(0, 7)]);

  const handleDecision = (next: "APPROVED" | "REJECTED") => {
    if (role === "staff") {
      setErrorMsg("최종 승인·반려는 'legal' 또는 'exec' 권한만 실행할 수 있어요.");
      log(`[staff] 보고서 ${next} 시도 차단 (권한 부족)`);
      return;
    }
    setErrorMsg("");
    const who = role === "exec" ? "박임원 (exec)" : "이법무 (legal)";
    setReportStatus(next);
    setApprover(who);
    log(`[${role}] HWPX 보고서 ${next} 처리 (${who})`);
  };

  const handleReset = () => {
    setRole("legal");
    setVendorBizNo("211-88-12345");
    setUseV21(false);
    setReportStatus("NONE");
    setDraft(null);
    setApprover("");
    setAsked(false);
    setErrorMsg("");
    setAudits(["[system] 초기 시드 상태(시방서 v2.0, 법무 기준 v1.0)로 초기화"]);
  };

  const makeDraft = () => {
    setReportStatus("DRAFT");
    setDraft({ by: role, useV21, vendor, ask: over });
    setApprover("");
    setAsked(false);
    setErrorMsg("");
    log(`[${role}] HWPX 검토 보고서 초안 생성 (고위험 ${review.riskCount}건)`);
  };

  const canSee = role !== "staff";
  const over = canSee && review.specRate > 0.1;
  const findings = [...review.findings].sort((a, b) => ORDER.indexOf(a.level) - ORDER.indexOf(b.level));
  const title = !canSee ? "회사 상한은 법무팀과 임원만 볼 수 있어요" : over ? "늦으면 무는 돈이 회사 상한을 넘어요" : "늦으면 무는 돈이 회사 상한 안이에요";
  const Mark = !canSee ? Lock : over ? TriangleAlert : CircleCheck;
  const status = {
    NONE: "",
    DRAFT: "초안 (담당자 승인 대기)",
    APPROVED: `승인 완료 (최종본) · ${approver}`,
    REJECTED: `반려 (재검토 필요) · ${approver}`,
  }[reportStatus];

  return (
    <div className={styles.wb}>
      <div className={styles.controls}>
        <span className={styles.role} id="wb-role">역할</span>
        <div className="fchips" role="group" aria-labelledby="wb-role">
          {ROLES.map((r) => (
            <button
              key={r.id}
              type="button"
              aria-pressed={role === r.id}
              onClick={() => {
                setRole(r.id);
                setErrorMsg("");
                log(`[${r.id}] 열람 역할 전환`);
              }}
            >
              {r.label}
            </button>
          ))}
        </div>
        <label className={styles.check}>
          <input
            type="checkbox"
            checked={useV21}
            onChange={(e) => {
              const checked = e.target.checked;
              setUseV21(checked);
              log(checked ? `[${role}] 개정 시방서 v2.1 (0.09%) 반영 → v2.0 자동 제외` : `[${role}] 시방서 v2.0 (0.15%) 기준으로 복원`);
            }}
          />
          <i aria-hidden="true"><Check /></i>
          고친 시방서 v2.1 쓰기
        </label>
      </div>

      <section className={styles.card} aria-labelledby="wb-result">
        <h2 id="wb-result" role="status" data-tone={!canSee ? undefined : over ? "warn" : "ok"}><Mark aria-hidden="true" /><span>{title}</span></h2>
        <dl className={styles.bars}>
          <Rate label="이 시방서" value={review.specRate} tone={over ? "warn" : "ac"} />
          <Rate label="국가 기준" value={0.125} />
          <Rate label="회사 상한" value={canSee ? 0.1 : null} tone="ac" />
        </dl>
        <p>하루 늦을 때마다 계약금에서 빠지는 비율이에요.</p>
        {status && <p className={styles.status} role="status"><b>{status}</b>{reportStatus === "DRAFT" && asked && role !== "exec" && " 역할을 임원으로 바꿔 승인해 봐요."}</p>}
        {draft && <DraftText draft={draft} role={role} />}
        {errorMsg && <p className={styles.alert} role="alert">{errorMsg}</p>}
        <div className={styles.acts}>
          {reportStatus === "DRAFT" ? (
            <>
              <button className="btn pri" type="button" onClick={() => handleDecision("APPROVED")}>승인</button>
              <button className="btn" type="button" onClick={() => handleDecision("REJECTED")}>반려</button>
            </>
          ) : (
            <>
              <button className="btn pri" type="button" onClick={makeDraft}>{reportStatus !== "NONE" ? "새 초안 만들기" : over ? "질문서 초안 만들기" : "보고서 초안 만들기"}</button>
              {reportStatus === "NONE" && over && (
                <button className={`btn ${styles.ask}`} type="button" onClick={() => { makeDraft(); setAsked(true); log(`[${role}] 임원 승인 요청`); }}>임원 승인 요청</button>
              )}
            </>
          )}
        </div>
      </section>

      <section className={styles.also} aria-labelledby="wb-also">
        <h2 id="wb-also">함께 확인한 것</h2>
        <ul>
          <li>
            {vendor.active ? <Check className={styles.ok} aria-hidden="true" /> : <X className={styles.bad} aria-hidden="true" />}
            <span><b>{vendor.active ? "협력사가 영업 중이에요" : vendor.status === "폐업자" ? "협력사가 문을 닫았어요" : "협력사가 쉬고 있어요"}</b><small>국세청 사업자 상태 조회</small></span>
          </li>
          <li>
            <Scale aria-hidden="true" />
            <span><b>국가 기준은 하루 0.125%예요</b><small>국가계약법 시행규칙 제75조</small></span>
          </li>
        </ul>
        <Fold title="협력사 바꾸기">
          <div className={styles.vendor}>
            <Field wide label="협력사" value={vendorBizNo} options={VENDORS.map((v) => [v.bizNo, v.name] as const)}
              onChange={(v) => { setVendorBizNo(v); log(`[${role}] 협력사 변경 (${v})`); }} />
            <p>{vendor.name}, {vendor.bizNo}. {vendor.note}</p>
          </div>
        </Fold>
        <Fold title="근거와 감사 로그">
          <p>고위험 {review.riskCount}건 · 최신본 {review.specVersion} · 구버전 문서 {review.excludedSuperseded}건 제외 · 권한 없는 문서 {review.excludedAcl}건 차단</p>
          <ul className={styles.list}>
            {findings.map((f) => (
              <li key={f.title}>
                <b>{f.level} · {f.title}</b>
                <p>{f.detail}</p>
                <small>{f.citation}</small>
              </li>
            ))}
          </ul>
          <h3>감사 로그</h3>
          <ul className={styles.audit}>
            {audits.map((entry, idx) => <li key={`${idx}-${entry}`}>{entry}</li>)}
          </ul>
          <button className="btn" type="button" onClick={handleReset}>초기화</button>
          <p className={labStyles.note}>
            사내 문서, 프로젝트 관리 시스템(PMS) 기록, 공공 API 네 곳(나라장터, 국세청, 법제처, 기업마당)의 저장된 응답을 대조했어요. 회사, 사업자등록번호, 공고, 지원사업, 금액은 지어낸 예시이고 법령 조항만 실제 내용이에요.
          </p>
        </Fold>
      </section>
    </div>
  );
}

/** 승인하거나 반려하기 전에 읽을 초안 본문. 실무자에게는 회사 기준과 비교한 내용을 가려요 */
function DraftText({ draft, role }: { draft: Draft; role: Role }) {
  const policy = draft.by !== "staff" && role !== "staff";
  const { findings, specVersion, specRate } = reviewOf(policy, draft.useV21, draft.vendor);
  return (
    <section className={styles.draft} aria-labelledby="wb-draft">
      <h3 id="wb-draft">{draft.ask ? "발주처에 보낼 질문서" : "입찰 서류 검토 보고서"}</h3>
      <p className={styles.meta}>시방서 {specVersion} · {draft.vendor.name} · {ROLES.find((r) => r.id === draft.by)?.label} 작성</p>
      {draft.ask && (
        <p>지체상금률을 국가 기준인 하루 0.125%보다 높은 하루 {specRate.toFixed(2)}%로 정한 근거를 알려 주세요. 국가 기준까지 낮출 수 있는지도 함께 답해 주세요.</p>
      )}
      <h4>{draft.ask ? "질문하기 전에 검토한 내용" : "검토한 내용"}</h4>
      <ul className={styles.list}>
        {[...findings].sort((a, b) => ORDER.indexOf(a.level) - ORDER.indexOf(b.level)).map((f) => (
          <li key={f.title}>
            <b>{f.level} · {f.title}</b>
            <p>{f.detail}</p>
            <small>{f.citation}</small>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** 비율 막대. 볼 수 없는 값은 막대 대신 글로 알려요 */
function Rate({ label, value, tone }: { label: string; value: number | null; tone?: "warn" | "ac" }) {
  return (
    <div>
      <dt>{label}</dt>
      <dd>
        {value === null ? <span className={styles.hidden}>볼 수 없어요</span> : (
          <>
            <i aria-hidden="true"><i data-tone={tone} style={{ width: `${(value / 0.15) * 100}%` }} /></i>
            <b>{value === 0.125 ? "0.125" : value.toFixed(2)}%</b>
          </>
        )}
      </dd>
    </div>
  );
}

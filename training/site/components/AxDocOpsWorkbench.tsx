"use client";

import { useMemo, useState } from "react";
import { CheckCircle2, ChevronRight, FileCheck2, RotateCcw, XCircle } from "lucide-react";
import { RateBars } from "./StudyFigures";
import styles from "./AxDocOpsWorkbench.module.css";

type Role = "staff" | "legal" | "exec";
type ReportStatus = "NONE" | "DRAFT" | "APPROVED" | "REJECTED";

type Finding = {
  level: "위험" | "주의" | "정상" | "참고";
  tone: "err" | "warn" | "ok" | "ac";
  title: string;
  detail: string;
  citation: string;
};

const ROLES: { id: Role; label: string }[] = [
  { id: "staff", label: "일반 담당자 (staff)" },
  { id: "legal", label: "법무팀 (legal)" },
  { id: "exec", label: "임원 (exec)" },
];

// 회사와 사업자등록번호는 지어낸 예시예요. 번호는 검증 숫자가 맞지 않아 실제 사업자와 겹치지 않아요.
const VENDORS = [
  { bizNo: "314-86-54320", name: "(주)구일엔지니어링", status: "폐업자", active: false, note: "2025-11-30 폐업 · 계약 보류 대상" },
  { bizNo: "120-81-98765", name: "(주)세움데이터", status: "휴업자", active: false, note: "휴업 상태 · 계약 전 소명 필요" },
  { bizNo: "211-88-12345", name: "(주)한빛시스템즈", status: "계속사업자", active: true, note: "부가가치세 일반과세자 · 정상" },
];

const ORDER = ["위험", "주의", "정상", "참고"];

export default function AxDocOpsWorkbench() {
  const [role, setRole] = useState<Role>("staff");
  const [vendorBizNo, setVendorBizNo] = useState<string>("314-86-54320");
  const [useV21, setUseV21] = useState<boolean>(false);
  const [reportStatus, setReportStatus] = useState<ReportStatus>("NONE");
  const [approver, setApprover] = useState<string>("");
  const [errorMsg, setErrorMsg] = useState<string>("");
  const [audits, setAudits] = useState<string[]>([
    "[system] 시방서 v1.0(구버전 제외) → v2.0(최신본), 법무 기준 v1.0(legal/exec 전용) 인덱싱",
  ]);

  const vendor = useMemo(
    () => VENDORS.find((v) => v.bizNo === vendorBizNo) ?? VENDORS[0],
    [vendorBizNo],
  );

  const review = useMemo(() => {
    const canSeeLegalPolicy = role === "legal" || role === "exec";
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
        tone: "ac",
        title: `사내 규정 대조 보류 (권한 없는 문서 ${excludedAcl}건)`,
        detail: `최신 시방서(${specVersion}, 지체상금률 하루 ${specRate.toFixed(2)}%)만 보여요. 사내 계약 기준은 법무팀과 임원만 볼 수 있어서 상한과 비교하지 못했어요. 역할을 법무팀이나 임원으로 바꿔서 확인해요.`,
        citation: specCite,
      });
    } else if (specRate > 0.1) {
      findings.push({
        level: "위험",
        tone: "err",
        title: `계약 리스크 · 지체상금률 초과 (${specRate.toFixed(2)}% > 0.10%)`,
        detail: `최신 시방서(${specVersion}) 조건이 사내 허용 상한(하루 0.10%)을 넘어요. 발주처(일을 맡긴 기관)에 질문하거나 임원의 예외 승인을 받아야 해요.`,
        citation: `${specCite} · ${policyCite}`,
      });
    } else {
      findings.push({
        level: "정상",
        tone: "ok",
        title: `계약 기준 충족 (${specRate.toFixed(2)}% ≤ 0.10%)`,
        detail: `개정 시방서(${specVersion})의 지체상금률이 사내 허용 상한(하루 0.10%) 안이에요. 이 항목은 예외 승인을 받지 않아도 돼요.`,
        citation: `${specCite} · ${policyCite}`,
      });
    }

    findings.push({
      level: vendor.active ? "정상" : "위험",
      tone: vendor.active ? "ok" : "err",
      title: `국세청 협력사 검증 · ${vendor.name} (${vendor.status})`,
      detail: `${vendor.bizNo} — ${vendor.note}`,
      citation: `[국세청 사업자상태조회 ${vendor.bizNo}]`,
    });

    findings.push({
      level: "주의",
      tone: "warn",
      title: "법제처 관련 법령 · 국가계약법 시행규칙 제75조",
      detail: "용역 계약의 지체상금률은 하루 0.125%가 기준이에요. 특수조건으로 더 높게 정했다면 그렇게 정한 근거를 확인해야 해요. 2026-12-22에 확인해 저장해 둔 내용이에요.",
      citation: "[법제처 국가계약법 시행규칙 제75조 · 시행 2026-12-10]",
    });

    findings.push({
      level: "참고",
      tone: "ac",
      title: "나라장터 공고 · 기업마당 AX 바우처 · PMS 이력 연계",
      detail: canSeeLegalPolicy
        ? "배정예산 4.8억원(나라장터) · NIPA AX 바우처 최대 2억원(기업마당) · PMS 과거 스캔 PDF 지연 및 폐업 협력사 이력 2건 확인."
        : "배정예산 4.8억원(나라장터) · NIPA AX 바우처 최대 2억원(기업마당) · PMS 과거 스캔 PDF 지연 이력 1건 확인.",
      citation: "[나라장터 20260415001-00] · [기업마당 PBLN_2026_000142] · [PMS PRJ-2025-04]",
    });

    const riskCount = findings.filter((f) => f.level === "위험").length;
    return { findings, riskCount, excludedSuperseded, excludedAcl, specVersion };
  }, [role, useV21, vendor]);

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
    setRole("staff");
    setVendorBizNo("314-86-54320");
    setUseV21(false);
    setReportStatus("NONE");
    setApprover("");
    setErrorMsg("");
    setAudits(["[system] 초기 시드 상태(시방서 v2.0, 법무 기준 v1.0)로 초기화"]);
  };

  const toneClass = (tone: Finding["tone"]) =>
    tone === "err"
      ? styles.tagErr
      : tone === "warn"
        ? styles.tagWarn
        : tone === "ok"
          ? styles.tagOk
          : styles.tagAc;

  const sorted = [...review.findings].sort((a, b) => ORDER.indexOf(a.level) - ORDER.indexOf(b.level));
  const row = (f: Finding) => (
            <li className={styles.row} key={f.title}>
              <span className={`${styles.tag} ${toneClass(f.tone)}`}>{f.level}</span>
              <div className={styles.rowBody}>
                <strong>{f.title}</strong>
                <p>{f.detail}</p>
                <span className={styles.cite}>{f.citation}</span>
              </div>
            </li>
  );

  return (
    <div className={styles.wb}>
      <div className={styles.heading}>
        <h2>검토 조건</h2>
        <button className={styles.reset} type="button" onClick={handleReset}>
          <RotateCcw size={15} aria-hidden="true" /> 초기화
        </button>
      </div>

      <div className="ax-presets" role="group" aria-label="열람 역할 선택">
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

      <div className={styles.controls}>
        <div className={styles.field}>
          <label htmlFor="wb-vendor">국세청 검증 협력사</label>
          <select
            id="wb-vendor"
            value={vendorBizNo}
            onChange={(e) => {
              setVendorBizNo(e.target.value);
              log(`[${role}] 협력사 변경 (${e.target.value})`);
            }}
          >
            {VENDORS.map((v) => (
              <option key={v.bizNo} value={v.bizNo}>
                {v.name} · {v.status} ({v.bizNo})
              </option>
            ))}
          </select>
        </div>

        <label className={styles.check}>
          <input
            type="checkbox"
            checked={useV21}
            onChange={(e) => {
              const checked = e.target.checked;
              setUseV21(checked);
              log(
                checked
                  ? `[${role}] 개정 시방서 v2.1 (0.09%) 반영 → v2.0 자동 제외`
                  : `[${role}] 시방서 v2.0 (0.15%) 기준으로 복원`,
              );
            }}
          />
          개정 시방서 v2.1 (지체상금률 0.09%) 반영
        </label>
      </div>

      <section className={styles.result}>
        <div className={styles.summaryHead}>
          <strong role="status">
            {review.riskCount ? `계약 전에 해결할 위험이 ${review.riskCount}건 있어요` : "위험으로 볼 항목이 없어요"}
          </strong>
          <span className={styles.govMeta}>
            최신본 {review.specVersion} · 구버전 문서 {review.excludedSuperseded}건 제외 · 권한 없는 문서 {review.excludedAcl}건 차단
          </span>
        </div>

        <ul className={styles.list}>{sorted.filter((f) => f.level !== "참고").map(row)}</ul>
        <details className="more">
          <summary><ChevronRight aria-hidden="true" />참고 {sorted.filter((f) => f.level === "참고").length}건 보기</summary>
          <ul className={styles.list}>{sorted.filter((f) => f.level === "참고").map(row)}</ul>
        </details>
        <RateBars spec={review.specVersion} rate={useV21 ? 0.09 : 0.15} limit={role === "staff" ? null : 0.1} />

        <div className={styles.hitl}>
          <div className={styles.hitlStatus} role="status">
            <strong>보고서(HWPX, 한글 파일) 상태:</strong>{" "}
            {reportStatus === "NONE" && "미생성"}
            {reportStatus === "DRAFT" && "초안 (담당자 승인 대기)"}
            {reportStatus === "APPROVED" && "승인 완료 (최종본)"}
            {reportStatus === "REJECTED" && "반려 (재검토 필요)"}
            <span>지금 역할: {ROLES.find((r) => r.id === role)?.label}</span>
            {approver && <span>승인자: {approver}</span>}
          </div>
          <div className={styles.actions}>
            {reportStatus !== "DRAFT" ? (
              <button
                className={styles.btnPrimary}
                type="button"
                onClick={() => {
                  setReportStatus("DRAFT");
                  setApprover("");
                  setErrorMsg("");
                  log(`[${role}] HWPX 검토 보고서 초안 생성 (고위험 ${review.riskCount}건)`);
                }}
              >
                <FileCheck2 size={15} aria-hidden="true" /> {reportStatus === "NONE" ? "HWPX 초안 생성" : "새 초안 만들기"}
              </button>
            ) : (
              <>
                <button className={styles.btnGhost} type="button" onClick={() => handleDecision("APPROVED")}>
                  <CheckCircle2 size={15} aria-hidden="true" /> 승인
                </button>
                <button className={styles.btnGhost} type="button" onClick={() => handleDecision("REJECTED")}>
                  <XCircle size={15} aria-hidden="true" /> 반려
                </button>
              </>
            )}
          </div>
        </div>

        {errorMsg && (
          <div className={styles.alert} role="alert">
            {errorMsg}
          </div>
        )}
      </section>

      <details className={`more ${styles.details}`}>
        <summary>
          <ChevronRight aria-hidden="true" />
          감사 로그와 자료 출처 ({audits.length}건)
        </summary>
        <div>
          <p className={styles.summaryText}>
            사내 문서, 프로젝트 관리 시스템(PMS) 기록, 공공 API 네 곳(나라장터, 국세청, 법제처, 기업마당)의 저장된 응답을 대조했어요. 회사, 사업자등록번호, 공고, 지원사업, 금액은 지어낸 예시이고 법령 조항만 실제 내용이에요.
          </p>
          <ul className={styles.auditList}>
            {audits.map((entry, idx) => (
              <li key={`${idx}-${entry}`}>{entry}</li>
            ))}
          </ul>
        </div>
      </details>
    </div>
  );
}

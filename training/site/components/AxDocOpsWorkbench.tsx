"use client";

import { useMemo, useState } from "react";
import {
  CheckCircle2,
  Database,
  FileCheck2,
  FileText,
  Globe,
  RotateCcw,
  ShieldAlert,
  Upload,
  XCircle,
} from "lucide-react";
import styles from "./AxDocOpsWorkbench.module.css";

type Role = "staff" | "legal" | "exec";

type DocItem = {
  id: string;
  familyId: string;
  title: string;
  version: string;
  format: string;
  isLatest: boolean;
  acl: Role[];
  penaltyRate?: number;
  summary: string;
  citation: string;
};

type VendorOption = {
  bizNo: string;
  name: string;
  status: string;
  statusCode: "01" | "02" | "03";
  taxType: string;
  riskFlag: string;
};

type Finding = {
  category: string;
  severity: "HIGH" | "MEDIUM" | "INFO" | "LOW";
  detail: string;
  citation: string;
};

type ReportItem = {
  id: number;
  title: string;
  role: Role;
  status: "DRAFT" | "APPROVED" | "REJECTED";
  approvedBy: string;
  highCount: number;
  citationsCount: number;
};

type AuditEntry = {
  id: number;
  role: Role | "system";
  action: string;
  detail: string;
};

const ROLES: { id: Role; label: string }[] = [
  { id: "staff", label: "일반 담당자 (staff)" },
  { id: "legal", label: "법무팀 (legal)" },
  { id: "exec", label: "임원 (exec)" },
];

const VENDORS: VendorOption[] = [
  {
    bizNo: "211-88-12345",
    name: "(주)한빛시스템즈",
    status: "계속사업자",
    statusCode: "01",
    taxType: "부가가치세 일반과세자",
    riskFlag: "정상",
  },
  {
    bizNo: "120-81-98765",
    name: "(주)세움데이터",
    status: "휴업자",
    statusCode: "02",
    taxType: "부가가치세 일반과세자",
    riskFlag: "계약 주의(휴업)",
  },
  {
    bizNo: "314-86-54321",
    name: "(주)구일엔지니어링",
    status: "폐업자",
    statusCode: "03",
    taxType: "국세청 미등록(폐업 2025-11-30)",
    riskFlag: "계약 보류(폐업)",
  },
];

const BASE_DOCS: DocItem[] = [
  {
    id: "spec-v1",
    familyId: "SPEC-AX-PORTAL",
    title: "공공 AX 문서 포털 구축 시방서",
    version: "v1.0",
    format: "HWPX",
    isLatest: false,
    acl: ["staff", "legal", "exec"],
    penaltyRate: 0.08,
    summary: "구버전 지체상금률 0.08% (v2.0 개정으로 검색 자동 제외)",
    citation: "[공공 AX 문서 포털 구축 시방서 v1.0 · C02]",
  },
  {
    id: "spec-v2",
    familyId: "SPEC-AX-PORTAL",
    title: "공공 AX 문서 포털 구축 시방서",
    version: "v2.0",
    format: "HWPX",
    isLatest: true,
    acl: ["staff", "legal", "exec"],
    penaltyRate: 0.15,
    summary: "Pre-Retrieval ACL·최신본 관리 필수, 특수조건 지체상금률 0.15% · 하자보수 24개월",
    citation: "[공공 AX 문서 포털 구축 시방서 v2.0 · C03]",
  },
  {
    id: "policy-legal",
    familyId: "POLICY-CONTRACT-RISK",
    title: "사내 공공입찰 계약 리스크 검토 기준",
    version: "v1.0",
    format: "HWPX",
    isLatest: true,
    acl: ["legal", "exec"],
    penaltyRate: 0.1,
    summary: "사내 허용 최대 지체상금률 0.10% 초과 시 발주처 질의 및 임원 예외 승인 필수",
    citation: "[사내 공공입찰 계약 리스크 검토 기준 v1.0 · C02]",
  },
];

const PMS_PROJECTS: {
  code: string;
  name: string;
  vendor: string;
  bizNo: string;
  status: string;
  risk: string;
  acl: Role[];
}[] = [
  {
    code: "PRJ-2025-04",
    name: "공공 문서 AI 검색 시범사업 (1차)",
    vendor: "(주)한빛시스템즈",
    bizNo: "211-88-12345",
    status: "완료",
    risk: "스캔 PDF 표 인식률 저하로 일정 2주 지연 이력 있음(HWPX 원본 확보 권장)",
    acl: ["staff", "legal", "exec"],
  },
  {
    code: "PRJ-2025-11",
    name: "건설 도면·시방서 전처리 외주 용역",
    vendor: "(주)구일엔지니어링",
    bizNo: "314-86-54321",
    status: "정산 보류",
    risk: "협력사 폐업 주의 — 국세청 사업자 상태 재확인 및 대체 협력사 검토 필요",
    acl: ["legal", "exec"],
  },
];

function severityClass(sev: Finding["severity"]): string {
  if (sev === "HIGH") return styles.pillErr;
  if (sev === "MEDIUM") return styles.pillWarn;
  if (sev === "LOW") return styles.pillOk;
  return styles.pillAc;
}

export default function AxDocOpsWorkbench() {
  const [role, setRole] = useState<Role>("staff");
  const [vendorBizNo, setVendorBizNo] = useState<string>("314-86-54321");
  const [uploadedV21, setUploadedV21] = useState<boolean>(false);
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [permissionError, setPermissionError] = useState<string>("");
  const [audits, setAudits] = useState<AuditEntry[]>([
    {
      id: 1,
      role: "system",
      action: "SEED_HWPX_DOCS",
      detail: "시방서 v1.0(구버전 제외) → v2.0(최신본), 사내 계약 리스크 기준(legal/exec 전용) 인덱싱 완료",
    },
  ]);

  const docs = useMemo<DocItem[]>(() => {
    if (!uploadedV21) return BASE_DOCS;
    return [
      ...BASE_DOCS.map((d) =>
        d.familyId === "SPEC-AX-PORTAL" ? { ...d, isLatest: false } : d,
      ),
      {
        id: "spec-v21",
        familyId: "SPEC-AX-PORTAL",
        title: "공공 AX 문서 포털 구축 시방서",
        version: "v2.1",
        format: "HWPX",
        isLatest: true,
        acl: ["staff", "legal", "exec"],
        penaltyRate: 0.09,
        summary: "개정본: 발주처 질의 반영으로 지체상금률 0.09%로 완화 조정",
        citation: "[공공 AX 문서 포털 구축 시방서 v2.1 · C01]",
      },
    ];
  }, [uploadedV21]);

  const visibleDocs = useMemo(
    () => docs.filter((d) => d.acl.includes(role)),
    [docs, role],
  );
  const visiblePms = useMemo(
    () => PMS_PROJECTS.filter((p) => p.acl.includes(role)),
    [role],
  );
  const selectedVendor = useMemo(
    () => VENDORS.find((v) => v.bizNo === vendorBizNo) ?? VENDORS[0],
    [vendorBizNo],
  );

  const review = useMemo(() => {
    const excludedSuperseded = docs.filter((d) => !d.isLatest).length;
    const latestDocs = docs.filter((d) => d.isLatest);
    const excludedAcl = latestDocs.filter((d) => !d.acl.includes(role)).length;
    const eligibleDocs = latestDocs.filter((d) => d.acl.includes(role));

    const specDoc = eligibleDocs.find((d) => d.familyId === "SPEC-AX-PORTAL");
    const policyDoc = eligibleDocs.find((d) => d.familyId === "POLICY-CONTRACT-RISK");

    const findings: Finding[] = [];

    if (specDoc?.penaltyRate !== undefined && policyDoc?.penaltyRate !== undefined) {
      if (specDoc.penaltyRate > policyDoc.penaltyRate) {
        findings.push({
          category: "계약 리스크 · 사내 규정 충돌",
          severity: "HIGH",
          detail: `최신 시방서(${specDoc.version}) 지체상금률 ${specDoc.penaltyRate.toFixed(2)}%가 사내 법무 기준 상한(${policyDoc.penaltyRate.toFixed(2)}%)을 초과합니다. 입찰 전 발주처 질의 또는 임원 예외 승인이 필요합니다.`,
          citation: `${specDoc.citation}, ${policyDoc.citation}`,
        });
      } else {
        findings.push({
          category: "계약 리스크 · 사내 규정 충족",
          severity: "LOW",
          detail: `최신 시방서(${specDoc.version}) 지체상금률 ${specDoc.penaltyRate.toFixed(2)}%는 사내 허용 상한(${policyDoc.penaltyRate.toFixed(2)}%) 이내입니다.`,
          citation: `${specDoc.citation}, ${policyDoc.citation}`,
        });
      }
    } else if (specDoc && excludedAcl > 0) {
      findings.push({
        category: "열람 권한 경계 (Pre-Retrieval ACL)",
        severity: "INFO",
        detail: `현재 역할('${role}')에서는 최신 시방서(${specDoc.version}, 지체상금률 ${specDoc.penaltyRate?.toFixed(2)}%)만 조회됩니다. 권한이 제한된 사내 법무 기준 ${excludedAcl}건이 검색 전 차단되었으므로, 계약 상한 대조는 'legal' 또는 'exec' 역할에서 확인하세요.`,
        citation: specDoc.citation,
      });
    }

    findings.push({
      category: "공공 API · 나라장터 입찰공고 (kr_g2b)",
      severity: "INFO",
      detail: "2026년 사내 문서 활용 AI 검색 및 HWPX 보고서 자동화 포털 구축 — 발주: 한국디지털행정진흥원 | 배정예산 4.8억원 | 마감 2026-05-12",
      citation: "[나라장터 공고 20260415001-00 · 한국디지털행정진흥원]",
    });

    findings.push({
      category: "공공 API · 국세청 협력사 상태검증 (kr_nts_biz)",
      severity: selectedVendor.statusCode === "01" ? "LOW" : "HIGH",
      detail: `${selectedVendor.name} (${selectedVendor.bizNo}) — 상태: ${selectedVendor.status} | ${selectedVendor.taxType} | 판정: ${selectedVendor.riskFlag}`,
      citation: `[국세청 사업자상태조회 ${selectedVendor.bizNo}]`,
    });

    findings.push({
      category: "공공 API · 법제처 관련 법령 (kr_law)",
      severity: "MEDIUM",
      detail: "국가를 당사자로 하는 계약에 관한 법률 시행규칙 제75조 — 용역 계약 지체상금률 원칙 0.125%(1000분의 1.25). 특수조건 상향 시 산정 근거 확인 필요.",
      citation: "[법제처 국가를 당사자로 하는 계약에 관한 법률 시행규칙 제75조 · 시행 20260101]",
    });

    findings.push({
      category: "공공 API · 기업마당 연계 지원사업 (kr_bizinfo)",
      severity: "INFO",
      detail: "2026년 중소·중견기업 AI 전환(AX) 바우처 지원사업(NIPA) — HWPX·PDF 사내 문서 AI 검색 및 보고서 자동 생성 도입 최대 2억원 지원",
      citation: "[기업마당 지원사업 PBLN_2026_000142 · NIPA]",
    });

    for (const p of visiblePms) {
      findings.push({
        category: "사내 PMS/ERP 수행 이력",
        severity: p.risk.includes("지연") || p.risk.includes("폐업") ? "MEDIUM" : "LOW",
        detail: `${p.name} (${p.vendor}, ${p.status}) — ${p.risk}`,
        citation: `[PMS ${p.code} · ${p.vendor}]`,
      });
    }

    const highCount = findings.filter((f) => f.severity === "HIGH").length;
    return {
      findings,
      highCount,
      eligibleDocsCount: eligibleDocs.length,
      excludedSuperseded,
      excludedAcl,
      summary: `역할 '${role}' 기준으로 최신 사내 문서 ${eligibleDocs.length}건(구버전 ${excludedSuperseded}건 제외, ACL ${excludedAcl}건 차단), 사내 PMS ${visiblePms.length}건, 공공 API 4종(Replay)을 교차 검토했습니다. 고위험(HIGH) 항목은 ${highCount}건입니다.`,
    };
  }, [docs, role, selectedVendor, visiblePms]);

  const appendAudit = (actorRole: Role | "system", action: string, detail: string) => {
    setAudits((prev) => [{ id: prev.length + 1, role: actorRole, action, detail }, ...prev.slice(0, 9)]);
  };

  const handleToggleV21 = () => {
    const next = !uploadedV21;
    setUploadedV21(next);
    appendAudit(
      role,
      next ? "DOCUMENT_INGEST_V21" : "DOCUMENT_RESET_V20",
      next
        ? "시방서 v2.1(지체상금률 0.09%) 업로드 → v2.0 자동 구버전 제외"
        : "시방서 기준을 초기 v2.0(지체상금률 0.15%) 상태로 되돌림",
    );
  };

  const handleCreateReport = () => {
    setPermissionError("");
    const id = reports.length + 1;
    const newReport: ReportItem = {
      id,
      title: `입찰 시방서 교차 검토 보고서 (${role})`,
      role,
      status: "DRAFT",
      approvedBy: "",
      highCount: review.highCount,
      citationsCount: review.findings.length,
    };
    setReports((prev) => [newReport, ...prev]);
    appendAudit(role, "REPORT_DRAFT_CREATED", `HWPX 초안 #${id} 생성 (고위험 ${review.highCount}건, 출처 ${review.findings.length}건)`);
  };

  const handleDecide = (reportId: number, decision: "APPROVED" | "REJECTED") => {
    if (role === "staff") {
      setPermissionError("보고서 최종 승인·반려는 'legal' 또는 'exec' 권한만 수행할 수 있습니다. 위 역할 버튼에서 권한을 전환해 보세요.");
      appendAudit(role, "REPORT_DECISION_DENIED", `보고서 #${reportId} ${decision} 시도 차단 (권한 부족)`);
      return;
    }
    setPermissionError("");
    const approver = role === "exec" ? "박임원 (exec)" : "이법무 (legal)";
    setReports((prev) =>
      prev.map((r) => (r.id === reportId ? { ...r, status: decision, approvedBy: approver } : r)),
    );
    appendAudit(role, `REPORT_${decision}`, `보고서 #${reportId} ${decision} 처리 (${approver}) → HWPX 상태 표기 갱신`);
  };

  const handleReset = () => {
    setRole("staff");
    setVendorBizNo("314-86-54321");
    setUploadedV21(false);
    setReports([]);
    setPermissionError("");
    setAudits([
      {
        id: 1,
        role: "system",
        action: "WORKBENCH_RESET",
        detail: "초기 시드 문서(시방서 v1.0/v2.0, 법무 기준 v1.0) 및 PMS 상태로 초기화",
      },
    ]);
  };

  return (
    <div className={styles.wb}>
      <div className={styles.bar}>
        <h2>역할 전환 · 열람 권한(ACL) 시뮬레이션</h2>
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
              setPermissionError("");
              appendAudit(r.id, "ROLE_SWITCH", `열람 역할을 '${r.label}'로 전환`);
            }}
          >
            {r.label}
          </button>
        ))}
      </div>

      <div className={styles.grid}>
        <div>
          <section className={styles.panel} aria-label="사내 문서함">
            <div className={styles.panelHead}>
              <h3><FileText size={16} aria-hidden="true" /> 사내 문서함 (HWPX)</h3>
              <span className={styles.meta}>{visibleDocs.length}건 열람 가능</span>
            </div>
            {visibleDocs.map((d) => (
              <div className={styles.item} key={d.id}>
                <div className={styles.itemTitle}>
                  <span className={`${styles.pill} ${d.isLatest ? styles.pillOk : styles.pillOld}`}>
                    {d.isLatest ? "최신본" : "구버전 제외"}
                  </span>
                  <span className={styles.pill}>{d.format}</span>
                  <span>{d.title} {d.version}</span>
                </div>
                <p className={styles.itemSub}>{d.summary}</p>
                <p className={styles.cite}>권한: {d.acl.join(", ")}</p>
              </div>
            ))}
            <div className={styles.actions}>
              <button className={styles.btnGhost} type="button" onClick={handleToggleV21}>
                <Upload size={14} aria-hidden="true" />
                {uploadedV21 ? "v2.0 시방서 상태로 되돌리기" : "개정본 시방서 v2.1 (0.09%) 업로드 시뮬레이션"}
              </button>
            </div>
          </section>

          <section className={styles.panel} aria-label="사내 PMS/ERP 이력">
            <div className={styles.panelHead}>
              <h3><Database size={16} aria-hidden="true" /> 사내 PMS/ERP 이력</h3>
              <span className={styles.meta}>{visiblePms.length}건 열람 가능</span>
            </div>
            {visiblePms.map((p) => (
              <div className={styles.item} key={p.code}>
                <div className={styles.itemTitle}>
                  <span className={styles.pill}>{p.code}</span>
                  <span>{p.name}</span>
                </div>
                <p className={styles.itemSub}>{p.vendor} ({p.bizNo}) · {p.status}</p>
                <p className={styles.cite}>{p.risk}</p>
              </div>
            ))}
          </section>
        </div>

        <div>
          <section className={styles.panel} aria-label="교차 검토 Q&A">
            <div className={styles.panelHead}>
              <h3><Globe size={16} aria-hidden="true" /> 교차 검토 결과 (사내 문서 + PMS + 공공 API 4종)</h3>
              <span className={styles.meta}>Replay 모드</span>
            </div>

            <div className={styles.controls}>
              <div className={styles.field}>
                <label htmlFor="wb-vendor">국세청 사업자상태조회 대상 협력사</label>
                <select
                  id="wb-vendor"
                  value={vendorBizNo}
                  onChange={(e) => setVendorBizNo(e.target.value)}
                >
                  {VENDORS.map((v) => (
                    <option key={v.bizNo} value={v.bizNo}>
                      {v.bizNo} — {v.name} ({v.status})
                    </option>
                  ))}
                </select>
              </div>
              <div className={styles.field}>
                <label htmlFor="wb-mode">공공 Open API 커넥터 4종</label>
                <select id="wb-mode" value="replay" disabled>
                  <option value="replay">kr_g2b · kr_nts_biz · kr_law · kr_bizinfo (Replay)</option>
                </select>
              </div>
            </div>

            <div className={styles.summary}>
              <div>{review.summary}</div>
              <div className={styles.govRow}>
                <span className={`${styles.pill} ${styles.pillOk}`}>최신본 전용</span>
                <span className={styles.pill}>구버전 제외 {review.excludedSuperseded}건</span>
                <span className={styles.pill}>ACL 차단 {review.excludedAcl}건</span>
                <span className={`${styles.pill} ${styles.pillAc}`}>공공 API 4종 연동</span>
              </div>
            </div>

            {review.findings.map((f, idx) => (
              <div className={styles.item} key={`${f.category}-${idx}`}>
                <div className={styles.itemTitle}>
                  <span className={`${styles.pill} ${severityClass(f.severity)}`}>{f.severity}</span>
                  <span>{f.category}</span>
                </div>
                <p className={styles.itemSub}>{f.detail}</p>
                <p className={styles.cite}>출처: {f.citation}</p>
              </div>
            ))}

            <div className={styles.actions}>
              <button className={styles.btnPrimary} type="button" onClick={handleCreateReport}>
                <FileCheck2 size={15} aria-hidden="true" />
                HWPX 검토 보고서 초안 생성 (HITL)
              </button>
            </div>
          </section>

          <section className={styles.panel} aria-label="HWPX 보고서 및 HITL 승인">
            <div className={styles.panelHead}>
              <h3><ShieldAlert size={16} aria-hidden="true" /> HWPX 검토 보고서 &amp; HITL 승인</h3>
              <span className={styles.meta}>{reports.length}건</span>
            </div>
            {permissionError && <div className={styles.alert} role="alert">{permissionError}</div>}
            {reports.length === 0 ? (
              <p className={styles.itemSub}>
                위에서 <strong>HWPX 검토 보고서 초안 생성</strong>을 누르면 초안이 생성되고, <code>legal</code> 또는 <code>exec</code> 권한에서 승인·반려할 수 있어요.
              </p>
            ) : (
              reports.map((r) => (
                <div className={styles.item} key={r.id}>
                  <div className={styles.itemTitle}>
                    <span
                      className={`${styles.pill} ${
                        r.status === "APPROVED"
                          ? styles.pillOk
                          : r.status === "REJECTED"
                            ? styles.pillErr
                            : styles.pillWarn
                      }`}
                    >
                      {r.status === "APPROVED" ? "승인 완료(최종본)" : r.status === "REJECTED" ? "반려" : "초안(승인 대기)"}
                    </span>
                    <span>#{r.id} {r.title}</span>
                  </div>
                  <p className={styles.itemSub}>
                    작성 역할: {r.role} · 고위험 {r.highCount}건 · 출처 {r.citationsCount}건 · 승인자: {r.approvedBy || "대기 중"}
                  </p>
                  <div className={styles.actions}>
                    <button className={styles.btnGhost} type="button" onClick={() => handleDecide(r.id, "APPROVED")}>
                      <CheckCircle2 size={14} aria-hidden="true" /> 승인 (legal/exec)
                    </button>
                    <button className={styles.btnGhost} type="button" onClick={() => handleDecide(r.id, "REJECTED")}>
                      <XCircle size={14} aria-hidden="true" /> 반려 (legal/exec)
                    </button>
                  </div>
                </div>
              ))
            )}
          </section>

          <section className={styles.panel} aria-label="감사 로그">
            <div className={styles.panelHead}>
              <h3>감사 로그 (Audit Trail)</h3>
              <span className={styles.meta}>최근 {audits.length}건</span>
            </div>
            <ul className={styles.auditList}>
              {audits.map((a) => (
                <li key={a.id}>
                  <code>[{a.role}]</code>
                  <strong>{a.action}</strong>
                  <span>{a.detail}</span>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </div>
  );
}

# Lab 06 · AX Desk `v0.6` — 엔터프라이즈 RAG, 권한·시점 필터링 및 보류(Abstention)

> 대응 강의: [사내 지식 시스템](https://axroadmap.com/ax/knowledge/) (Tier 2 · Engineering Track)

## 목표

사내 규정 18건(구판·현행·시행 예정, 부서별 열람 권한, 상충 규정 포함)을 대상으로 **검색 전 권한·시점 필터링(Pre-Retrieval ACL & Temporal Filter)**, **하이브리드 검색(BM25 + Bag-of-Words 코사인 유사도 + RRF)**, **필수 인용(Citation) 및 보류(Abstention)** 파이프라인을 구현한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **검색 전 권한·시점 필터링 (`filter_accessible_docs`)**
   - 임베딩·점수 계산을 수행하기 **전에** `user_role in doc.readers`를 검사해 권한 없는 문서(예: 재무팀 전용 `FIN-*`, 인사팀 전용 `HR-*`)를 후보군에서 완전히 제외한다.
   - 기준일(`as_of_date`, `YYYY-MM-DD`)에 대해 `doc.effective_from <= as_of_date`이고, `doc.effective_until is None or as_of_date <= doc.effective_until`인 유효 문서만 남긴다.
   - 만료된 구판(`TR-01`, `RET-02`)과 시행 예정판(`TR-03`)은 검색 풀에 절대 진입하지 않는다.
2. **하이브리드 검색 + RRF (`hybrid_search`)**
   - 한국어 공백 토큰과 2-gram(바이그램)을 함께 추출해 복합어(`출장식비`/`식비`, `반품배송비`/`배송비`)와 규정 코드(`TR-02`, `RET-04`)를 모두 색인한다.
   - **BM25**(`k1=1.5, b=0.75`)와 **TF-IDF 코사인 유사도**를 각각 계산한 뒤, **Reciprocal Rank Fusion(RRF, `k=60`)**으로 순위를 결합한다.
   - 두 점수가 모두 0인 문서는 결과에서 제외한다.
   - TF-IDF 값은 `(1 + ln(빈도)) × (ln((N + 1) / (df + 1)) + 1)`로 계산한다(`N`은 문서 수, `df`는 그 토큰이 든 문서 수). 기준값 `0.12`는 이 식의 점수에 맞춘 값이다.
3. **필수 인용(Mandatory Citation) 및 보류(Abstention) (`answer_query`)**
   - 검색 결과가 없거나 최상위 점수가 임계치 미만(`vector_score < min_vector_score`, 기본 `0.12`)이면 `status="abstain"`을 반환한다(`abstain_reason="no_authorized_policy"` 또는 `"low_relevance"`).
   - **상충 규정 감지**: 검색된 유효 문서 중 최상위 문서와 같은 `policy_group`에 속하는 문서가 2건 이상이고, 시행일(`effective_from`)이나 판(`policy_version`)이 다르거나 `mutually_exclusive=True`인 문서가 있으면(예: 같은 날 시행된 택시비 마감일 규정 `TR-05` 20일 vs `TR-06` 25일), 임의로 하나를 고르지 않고 `status="abstain"`, `abstain_reason="conflicting_policies"`와 함께 충돌 문서 인용을 모두 반환한다.
   - **보완 조항은 충돌이 아니다**: 같은 `policy_group`이라도 시행일과 판이 같고 `mutually_exclusive=False`인 조항끼리는 보류하지 않고, 최상위 조항을 인용해 답한다.
   - 정상 답변(`status="answered"`)에는 반드시 `Citation(doc_id, effective_from, quote)`를 포함하며, `quote`는 원문 `doc.text`와 정확히 일치해야 한다.

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증
pytest 06-enterprise-rag/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 06-enterprise-rag/tests

# 3) 권한·시점·상충·동의어 시나리오 평가 리포트 출력
python3 06-enterprise-rag/solution/run_rag_demo.py
```

## 출장 식비가 2만 원, 3만 원, 4만 원?

가상 규정 일곱 건 중 어느 문장을 모델에 건넬까요? 선 하나가 문서 한 건이에요. 출장일을 바꿔 보고, ‘정산 예외 처리’에서는 직원과 재무팀의 결과를 비교해 보세요.

<!-- visual -->

2026년 7월 1일에 출장 간 직원에게는 하루 3만 원인 `TR-02`가 적용돼요. `TR-01`은 5월 말에 폐지됐고, `TR-03`은 내년부터 시행돼요. **검색 유사도가 아무리 높아도 열람 권한과 기준일에 맞지 않는 문서는 근거로 쓸 수 없어요.**

---

## 1. 프로덕션에서 자주 터지는 4가지 실패 모드

벡터 DB(문장을 숫자 벡터로 바꿔 저장하고 비슷한 것을 찾는 데이터베이스)에 사내 문서를 넣고 프롬프트로 묶는 데모는 반나절이면 만들어요. 그런데 실제 사내 운영에 올리면 아래 네 곳에서 사고가 나요.

1. **사후 필터링(Post-Retrieval ACL)으로 생기는 권한 유출** · 전체 문서를 먼저 검색한 뒤, 열람 권한(ACL)은 LLM 프롬프트에서 “권한 없으면 말하지 마”라고 막는 방식이에요. 이러면 재무팀 전용(`FIN-01`)·인사팀 전용(`HR-02`) 문서가 컨텍스트에 들어가 간접 유출돼요.
2. **구판·시행 예정판 혼선(Temporal Drift)** · 폐지된 식비 규정(`TR-01`, 2만 원)이나 아직 시행 전인 개정안(`TR-03`, 4만 원)이 문장 유사도가 높다는 이유로 검색 상위에 올라 오안내를 내요.
3. **단일 검색 방식의 사각지대** · 키워드 검색만 쓰면 “출장 밥값”으로 “출장 식비 한도”를 놓쳐요. 벡터 검색만 쓰면 규정 코드(`TR-02`, `RET-04`)나 ‘국내 출장’과 ‘해외 출장’ 같은 조건 차이가 흐려져요.
4. **상충 규정·근거 부재 시 억지 답변** · 같은 날 시행된 택시비 마감일 규정이 `TR-05`(20일)와 `TR-06`(25일)으로 충돌하거나 아예 규정이 없는데도, 모델이 둘 중 하나를 임의로 골라 그럴듯하게 답해요.

---

## 2. 아키텍처와 트레이드오프: AX Desk `v0.6` 엔터프라이즈 RAG 파이프라인

엔터프라이즈 RAG(문서를 검색해 근거로 붙여 답하는 방식)에서 중요한 것은 모델 크기가 아니에요. **검색 전 검문소**(Pre-Retrieval Gate)와 보류(Abstention, 근거가 부족하면 답하지 않는 것) 규칙이에요.

```mermaid
flowchart TD
    Q["질문 + 로그인 역할(user_role) + 기준일(as_of_date)"] --> F1["1. 검색 전 ACL · 시행일 필터\n권한 외 · 구판 · 시행 예정 원천 제외"]
    F1 --> F2["2. 하이브리드 검색 + RRF\nBM25(키워드) + TF-IDF 코사인(글자 겹침)"]
    F2 --> F3{"3. 관련도 · 상충 검증"}
    F3 -->|권한 문서 없음 · 관련도 미달 · 정책 상충| AB["답변 보류 (abstain)\n담당자 확인 요청"]
    F3 -->|단일 유효 근거 확보| ANS["4. 필수 원문 인용 답변\ndoc_id + effective_from + 원문 인용"]
```

### 검색·청킹 방식별 트레이드오프

| 구성 방식 | 장점 | 한계 | 적합한 구간 |
| :--- | :--- | :--- | :--- |
| **키워드 전용 (BM25)** | 규정 코드(`TR-02`), 고유명사 정확도 높음 | 규정에 “밥값”이라는 말이 없으면 “식비” 규정을 놓침 | 규정 번호·에러 코드 조회 |
| **벡터 전용 (Embedding)** | 유사 표현·구어체 질문 포착에 강함 | ‘국내’ vs ‘해외’, 숫자·코드 구분 약함 | FAQ 자연어 의미 검색 |
| **하이브리드 + RRF** | 한쪽이 놓친 문서를 다른 쪽이 올려 줌 | 인덱스 2종 유지·임계치 튜닝 필요 | 사내 규정·CS 정책 프로덕션 RAG |
| **고정 길이 청킹 vs 조항 단위 청킹** | 조항 단위(제목+조건+예외+메타데이터)가 문맥 보존 우수 | 문서 전처리 파서 설계 필요 | 규정·약관·계약서 문서 |

### 두 검색의 순위를 RRF로 합쳐요

RRF(Reciprocal Rank Fusion)는 두 검색의 점수 대신 순위를 더하는 방법이에요. 랩에 “출장 밥값 얼마예요?”라고 물으면 `TR-02`의 BM25 점수는 8.72이고 코사인은 0.20이에요. 눈금이 달라서 그대로 더하면 코사인은 결과를 거의 바꾸지 못해요. 그래서 검색마다 `1 / (60 + 순위)`를 구해 더해요.

| 문서 | BM25 순위 | 코사인 순위 | 더한 값 |
| :--- | ---: | ---: | :--- |
| `TR-02` 국내 출장 식비 | 1위 | 1위 | 1/61 + 1/61 = 0.0328 |
| `TR-07` 숙박비 | 2위 | 2위 | 1/62 + 1/62 = 0.0323 |
| `TR-04` 해외 출장 식비 | 3위 | 3위 | 1/63 + 1/63 = 0.0317 |

한쪽에서 1위이고 다른 쪽에서 3위라면 1/61 + 1/63 = 0.0323이에요. 60은 1위 하나가 결과를 독차지하지 않게 차이를 줄이는 값이에요.

### 이 랩의 코사인은 뜻을 비교하지 않아요

랩은 외부 모델 없이 돌아가도록 두 번째 검색을 TF-IDF로 만들었어요. TF-IDF는 문서에 자주 나오면서 다른 문서에는 드문 글자에 큰 값을 주는 계산이에요. 질문과 문서에 같은 글자가 있어야 점수가 나요. 뜻이 비슷한 문장을 찾는 검색은 임베딩(문장의 뜻을 숫자 벡터로 바꾼 것)을 써요. 만드는 방법은 [임베딩과 유사도](/chapters/146-embeddings/)와 [벡터 RAG와 벡터 DB 고르기](/ax/vector-rag/)에서 다뤄요.

그런데도 “밥값”으로 식비 규정이 나와요. 규정마다 `keywords` 칸에 찾을 만한 말을 사람이 적어 뒀기 때문이에요.

---

## 3. 프로덕션 스펙: 메타데이터 스키마와 보류(Abstention) 조건

검색 단위인 **청크**(Chunk)에는 본문만 넣지 말고 열람 권한(`readers`), 시행 기간(`effective_from`, `effective_until`), 같은 주제를 묶는 그룹 키(`policy_group`)를 반드시 붙여요. 직원이 쓸 만한 다른 말은 `keywords`에 적어요. 한 묶음에 규정이 여럿일 수 있으니, 충돌인지 가려낼 판 번호(`policy_version`)와 함께 쓸 수 없는 규정이라는 표시(`mutually_exclusive`)도 적어요. 아래는 랩 데이터의 택시비 규정 `TR-05`에서 이 칸들을 옮긴 거예요.

```json
{
  "doc_id": "TR-05",
  "policy_group": "taxi_deadline",
  "policy_version": "ga-2026.06",
  "mutually_exclusive": true,
  "title": "야근 및 출장 택시비 정산 마감일 (총무 공지)",
  "readers": ["staff", "support", "finance"],
  "effective_from": "2026-06-01",
  "effective_until": null,
  "text": "출장 및 야근 택시비 영수증은 매월 20일까지 경비 시스템에 등록해야 당월 정산됩니다.",
  "keywords": ["택시비", "택시", "마감일", "정산", "영수증"]
}
```

`effective_until`이 `null`이면 끝나는 날을 정하지 않은 규정이에요. `TR-06`은 묶음과 시행일이 `TR-05`와 같은데 판이 `fin-2026.06`이고 마감일이 25일이라 둘은 충돌해요. `policy_version`과 `mutually_exclusive`를 적지 않은 규정은 랩에서 빈 글자와 `false`로 읽어요.

### 답변 vs 보류 판정 계약

| 상황 | `status` | `abstain_reason` | 반환 동작 |
| :--- | :--- | :--- | :--- |
| 유효한 단일 규정 일치 | `answered` | `null` | `doc_id`, `effective_from`, 원문 그대로 인용(`quote`) 포함 |
| 권한·기준일 내 일치 문서 없음 | `abstain` | `no_authorized_policy` | 미인가 문서 ID 노출 없이 담당자 확인 안내 |
| 최상위 문서 관련도 임계치 미달 | `abstain` | `low_relevance` | 추측 답변 차단, 담당자 문의 안내 |
| 같은 `policy_group` 유효 문서가 2건 이상이고, 시행일이나 판이 다르거나 `mutually_exclusive`가 `true` | `abstain` | `conflicting_policies` | 충돌 문서 인용을 모두 제시하고 정정 전까지 보류 |
| 같은 `policy_group` 유효 문서가 2건 이상이지만, 시행일과 판이 같은 보완 조항 | `answered` | `null` | 순위가 가장 높은 조항을 원문 그대로 인용 |

보완 조항은 한 규정을 나눠 적은 조항이에요. 같은 반품 안내에 “7일 이내에 신청해요”와 “영수증을 동봉해요”가 따로 있어도 서로 어긋나지 않아요. 같은 묶음에 문서가 두 건이라고 무조건 보류하면 이런 질문에도 답하지 못해요.

---

## 4. 실제 평가 결과 (`labs/06-enterprise-rag`)

아래 결과는 버전 관리된 사내 규정 18건(`labs/06-enterprise-rag/data/company_policies.json`)으로 `labs/06-enterprise-rag/solution/run_rag_demo.py`를 실행한 실제 출력이에요.

| 시나리오 | 역할 | 기준일 | 상태 | 인용 / 보류 사유 | 검증 결과 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 국내 출장 “밥값” 한도 (구어체) | `staff` | 2026-07-01 | `answered` | `TR-02` (`2026-06-01`) | 구판·개정안 제외, 현행 3만 원 일치 |
| 국내 출장 식비 한도 (구판 시점) | `staff` | 2026-05-15 | `answered` | `TR-01` (`2025-01-01`) | 과거 시점 기준 구판 2만 원 정확 조회 |
| 국내 출장 식비 한도 (개정 시점) | `staff` | 2027-01-10 | `answered` | `TR-03` (`2027-01-01`) | 시행일 도래 시 4만 원 자동 전환 |
| 재무 전용 정산 예외 — 일반 직원 | `staff` | 2026-07-01 | `abstain` | `conflicting_policies` (`TR-05`, `TR-06`) | `FIN-01`은 나오지 않음. 보류 사유는 질문과 다른 택시비 규정 |
| 재무 전용 정산 예외 — 재무팀 | `finance` | 2026-07-01 | `answered` | `FIN-01` (`2026-01-01`) | 권한 확인 후 정상 인용 |
| 인사 전용 징계 회의록 — 일반 직원 | `staff` | 2026-07-01 | `abstain` | `no_authorized_policy` | `HR-02` 원천 차단 |
| 상충 규정 — 택시비 마감일 | `staff` | 2026-07-01 | `abstain` | `conflicting_policies` (`TR-05`, `TR-06`) | 20일 vs 25일 충돌 감지 후 보류 |
| 파손/오배송 무료 반품 예외 | `support` | 2026-07-01 | `answered` | `RET-04` (`2026-01-01`) | 일반 배송비(`RET-03`)와 구분해 예외 인용 |
| 규정에 없는 질문 (전기차 충전) | `staff` | 2026-07-01 | `abstain` | `low_relevance` | 억지 답변 대신 보류 |

네 번째 행을 봐요. 직원이 “마감일 경과 정산 예외 처리 기준”을 물었는데 보류 사유로 택시비 규정 두 건이 나왔어요. 권한 필터가 `FIN-01`을 먼저 빼서, 남은 문서 가운데 “정산”과 “마감일”이 겹치는 택시비 규정이 1위로 올라온 거예요. 그 두 건이 마침 서로 충돌해서 보류됐어요. 재무 규정은 새지 않았지만, 보류한 까닭은 질문과 상관이 없어요.

이 사유를 그대로 보여 주면 직원은 택시비 규정이 잘못됐다고 이해해요. 화면에는 “확인할 수 있는 규정을 찾지 못했어요. 재무팀에 문의해 주세요.”처럼 다음에 할 일을 적어요. 볼 수 없는 규정이 있다는 사실도 알리지 않아요. `abstain_reason`과 문서 번호는 담당자가 보는 기록에 남겨요. 충돌이 있다고 재무팀에 고치라고 요청하기 전에는 질문이 정말 그 규정을 묻는지부터 봐요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·사내 지식 관리자·운영 담당자는 아래 순서로 **RAG 데이터 거버넌스와 오답 진단 기준**을 확정해요.

1. [**내부망 규정 조회 실습**](/ax/projects/intranet/#practice)에서 권한별·날짜별 검색 결과를 직접 검증해요. 실습 파일은 4절의 18건과 다른 7건짜리 묶음이에요. 번호가 같아도 시행일이 달라요. 표현이 다른 동의어(“밥값”과 “식비”)도 목록으로 정리해요.
2. 오답이 나왔을 때 **검색(Retrieval) · 답변 생성(Generation) · 원문 관리(Source)** 세 단계 중 어디를 고칠지 나눠 평가표를 만들어요.
   - 구판 `TR-01`이 검색됨: **검색·시점 필터 결함**
   - `TR-02`(“하루 3만 원”)를 받고 “한 끼 3만 원”으로 답함: **답변 생성 충실도 결함**
   - `TR-05`(20일)와 `TR-06`(25일)이 함께 유효함: **원문 관리 충돌 (보류 후 원문 정정)**
3. 문서별 열람 권한과 민감 정보 경계 규칙은 [**데이터 전송 범위와 도구 권한 나누기**](/tips/harness/security/)와 함께 점검해요.

---

## Tier 2 · 엔지니어링 트랙 (GitHub 코드 랩)

개발자는 레포지토리의 `labs/06-enterprise-rag/`에서 **AX Desk `v0.6` 엔터프라이즈 RAG 엔진**을 직접 구현하고 10개 자동화 테스트를 통과시켜요. 외부 벡터 DB나 pip 패키지 없이 Python 3.11+ 표준 라이브러리로 BM25, TF-IDF 코사인, RRF(여러 검색 결과의 순위를 합치는 방법)를 모두 구현해요.

### 구현 과제 (`labs/06-enterprise-rag/starter/rag_engine.py`)

- `filter_accessible_docs`: 검색 점수 계산 전 `user_role` ACL 및 `effective_from` / `effective_until` 시점 필터링 강제
- `hybrid_search`: 한국어 단어 + 2-gram 토큰화 기반 BM25와 TF-IDF 코사인 유사도를 RRF(`k=60`)로 결합. TF-IDF 값은 `(1 + ln(빈도)) × (ln((N + 1) / (df + 1)) + 1)`로 계산(`N`은 문서 수, `df`는 그 토큰이 든 문서 수). `answer_query`의 기준값 0.12는 이 식의 점수에 맞춘 값이라, 식을 바꾸면 기준값도 다시 정해야 해요
- `answer_query`: 관련도 미달(`low_relevance`)·미인가(`no_authorized_policy`)·같은 `policy_group` 안의 충돌(`conflicting_policies`) 시 보류(`abstain`)하고, 정상 답변에는 원문 일치 인용(`Citation`)을 강제. 충돌은 시행일이나 판이 다르거나 `mutually_exclusive`가 `true`일 때만이고, 보완 조항에는 답변

### 실행 및 검증 명령어

저장소 맨 위 폴더에서 시작해요. 직접 채운 `starter`에 10개 테스트를 돌려요.

```bash
cd labs
AX_LAB_TARGET=starter pytest 06-enterprise-rag/tests
```

막히면 완성본(`solution`)이 통과하는지 보고, 4절의 표를 만든 데모도 돌려 봐요.

```bash
pytest 06-enterprise-rag/tests
python3 06-enterprise-rag/solution/run_rag_demo.py
```

Windows에서는 Git Bash를 열고 `python3`만 `python`으로 바꿔 쳐요. PowerShell은 명령 앞에 붙은 `AX_LAB_TARGET=starter`를 알아듣지 못해요. [실습 환경 준비](/ax/setup/) 2절의 방법으로 나눠 쳐요.

### 확인 과제: `keywords`를 비우면 “밥값”이 찾아질까요?

`keywords`를 모두 비운 규정과 원래 규정에 같은 질문을 해 봐요. 결과를 먼저 예상한 뒤 `labs/06-enterprise-rag/solution/` 폴더에 `no_keywords.py`로 저장하고, 그 폴더에서 `python3 no_keywords.py`로 돌려요.

```python
from dataclasses import replace
from pathlib import Path

from rag_engine import answer_query, load_policies

docs = load_policies(Path("../data/company_policies.json"))
without = [replace(doc, keywords=[]) for doc in docs]

for question in ("출장 밥값 얼마예요?", "점심값 얼마까지 돼요?"):
    for name, data in (("keywords 있음", docs), ("keywords 비움", without)):
        result = answer_query(question, data, user_role="staff", as_of_date="2026-07-01")
        found = [c.doc_id for c in result.citations]
        print(question, "|", name, "|", result.status, found or result.abstain_reason)
```

<details>
<summary>출력과 풀이</summary>

```
출장 밥값 얼마예요? | keywords 있음 | answered ['TR-02']
출장 밥값 얼마예요? | keywords 비움 | abstain low_relevance
점심값 얼마까지 돼요? | keywords 있음 | abstain low_relevance
점심값 얼마까지 돼요? | keywords 비움 | abstain low_relevance
```

“밥값”은 `keywords`에 적혀 있을 때만 찾아져요. “점심값”은 아무도 적어 두지 않아서 처음부터 보류예요. 직원이 쓰는 말을 모아 `keywords`에 더하거나, 두 번째 검색을 임베딩으로 바꿔요. 임베딩으로 바꿔도 앞의 권한과 시행일 필터는 그대로 둬요.

</details>

---

## 공식 문서

- [Microsoft의 RAG 구성과 하이브리드 검색](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview)
- [문서 분할 방법과 선택 기준](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents)
- [문서별 열람 권한 적용](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview)

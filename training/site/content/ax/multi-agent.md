## 에이전트를 여러 개로 나누면 더 똑똑해질까요?

반품 문의 하나에 “조회 에이전트”, “규정 에이전트”, “답변 에이전트”를 따로 두면 그럴듯해 보여요. 그런데 셋이 같은 대화를 다 봐야 한다면, 나눌 때마다 앞의 맥락을 요약해 넘기느라 비용은 늘고 정보는 빠져요. 아래 도해에서 업무 예시를 골라 다섯 질문에 답하고, 어떤 구조가 맞는지 확인해 보세요.

<!-- visual -->

수거 일정 안내는 단계마다 같은 맥락을 봐야 해서 나누지 않아요. 경쟁사 다섯 곳의 정책을 조사하는 일은 서로 기다릴 필요가 없어서 서브에이전트로 나눠 볼 만해요. 대화 중 정산 영역으로 넘어가야 하는 문의는 핸드오프가 맞아요. **멀티 에이전트는 기본값이 아니라, 나눌 이유가 있을 때 비용을 알고 고르는 구조예요.**

이 강의는 언제 나누고 언제 나누지 않을지, 나눈다면 어떤 패턴을 쓰고 에이전트 사이에 무엇을 넘길지 정해요. [AI 에이전트와 도구 호출](/ax/agents/)의 인계 요약을 에이전트끼리 주고받는 계약으로 넓혀요.

---

## 1. 먼저 단일 에이전트부터

세 공식 자료가 같은 방향을 가리켜요.

- OpenAI의 「에이전트 만들기 실무 가이드」는 단일 에이전트의 능력을 먼저 최대한 끌어올리라고 권하고, 분기 로직이 복잡하거나 도구가 겹쳐서 고르기를 틀릴 때 나누라고 적어요.
- LangChain 멀티 에이전트 문서는 “모든 복잡한 작업에 이 방식이 필요하지는 않다”고 적고, 한 에이전트에 도구가 너무 많아 고르기를 틀릴 때를 검토할 신호로 들어요.
- Anthropic의 「효과적인 에이전트 만들기」 글은 가장 단순한 해법에서 시작해 필요할 때만 복잡도를 올리라고 해요.

나누기 전에 할 일은 [도구 호출 API로 직접 짜기](/ax/tool-calling/)에서 본 것들이에요. 도구 설명을 고치고, 겹치는 도구를 합치고, 같은 평가셋으로 다시 재요. 그래도 안 될 때 나눠요.

---

## 2. 공개된 수치로 본 득과 실

Anthropic은 2025-06-13에 자사 리서치 기능을 멀티 에이전트로 만든 과정을 공개했어요. 글에 적힌 값은 아래와 같아요.

| 항목 | 글에 적힌 값 | 읽는 법 |
| :--- | :--- | :--- |
| 성능 | 주 에이전트 하나와 서브에이전트 여러 개 구성이 단일 에이전트보다 내부 리서치 평가에서 90.2% 앞섰어요 | 넓게 나눠 찾는 리서치 질문에서 잰 값이에요 |
| 토큰 | 에이전트는 일반 채팅의 약 4배, 멀티 에이전트는 약 15배를 썼어요 | 같은 질문에 비용이 몇 배가 될 수 있어요 |
| 원인 | 한 평가(BrowseComp)에서 성능 편차(분산)의 80%가 토큰 사용량으로 설명됐어요. 세 요인을 합치면 95%였어요 | 결과가 좋고 나쁨의 상당 부분이 얼마나 많이 읽었는지에 달려 있었다는 뜻이에요 |
| 시간 | 병렬로 돌려 복잡한 질의의 조사 시간을 최대 90% 줄였어요 | 서로 기다리지 않는 하위 작업일 때만이에요 |
| 맞지 않는 일 | 모든 에이전트가 같은 맥락을 공유해야 하거나 에이전트 사이 의존이 많은 일. 코딩은 나란히 할 작업이 적은 예로 들어요 | 반품 문의 한 건 처리가 여기에 가까워요 |

이 값은 Anthropic의 업무와 평가셋에서 나왔어요. 우리 업무에서 나눌 가치가 있는지는 우리 평가셋으로 단일 에이전트와 비교하고, [비용 한도와 사용량 통제](/ax/cost-control/)의 완료 업무 1건당 총비용으로 판단해요.

---

## 3. 나누는 패턴 다섯 가지

LangChain 멀티 에이전트 문서는 아래 다섯 가지로 나눠요. OpenAI Agents SDK와 Anthropic 글에 대응하는 이름도 같이 적었어요.

| 패턴 | 동작 | 최종 답의 책임 | 맞는 경우 | 다른 문서의 이름 |
| :--- | :--- | :--- | :--- | :--- |
| 서브에이전트 | 주 에이전트가 하위 에이전트를 도구처럼 불러 결과를 받아요 | 주 에이전트 | 하위 작업을 나란히 돌리고, 사용자가 하위 에이전트와 직접 말할 필요가 없을 때 | OpenAI `Agent.as_tool()`, Anthropic 오케스트레이터와 워커 |
| 핸드오프 | 상태에 따라 대화의 주도권을 다른 에이전트에 넘겨요 | 넘겨받은 에이전트 | 사용자와 여러 단계 대화를 이어 가며 담당 영역이 바뀔 때 | OpenAI 핸드오프(자동으로 돌아오지 않아요) |
| 스킬 | 한 에이전트가 필요할 때 전문 지시와 지식을 불러와요. 주도권은 그대로예요 | 그 에이전트 | 단순하고 집중된 작업 | 에이전트 스킬(`SKILL.md`) |
| 라우터 | 입력을 분류해 전문 에이전트로 보내고 결과를 합쳐요 | 라우터 코드 | 영역마다 맥락이 크고 서로 독립적일 때 | Anthropic 라우팅 워크플로 |
| 직접 짠 흐름 | LangGraph로 고정 단계와 에이전트 단계를 섞어요 | 그래프를 짠 사람 | 위 넷으로 표현이 안 될 때 | Anthropic 워크플로 패턴 |

[에이전트 프레임워크](/ax/agent-frameworks/) 4절에서 만든 그래프에는 에이전트가 없어요. 승인을 기다리는 노드도, 접수하는 노드도 코드가 정한 일만 해요. 그 앞에 문의를 읽고 접수 내용을 정리하는 노드를 더하고, 노드 안에서 `create_agent`로 만든 에이전트를 부르면 표의 “직접 짠 흐름”이 돼요. 승인과 접수는 그대로 코드에 남아요. 한 업무에서 판단이 필요한 단계가 하나뿐이라면 에이전트도 그 단계에만 있으면 돼요.

스킬은 에이전트를 늘리지 않아요. 지시문을 필요할 때만 불러오니 맥락을 아끼면서 단일 에이전트로 남을 수 있어요. 나누고 싶은 이유가 “지시문이 너무 길어서”라면 스킬부터 검토해요.

```mermaid
flowchart TD
    Q["업무 하나"] --> S{"단계마다 같은 맥락이 필요?"}
    S -->|예| ONE["단일 에이전트 · 고정 워크플로"]
    S -->|아니요| D{"사용자가 영역별 담당과 직접 대화?"}
    D -->|예| HO["핸드오프"]
    D -->|아니요| P{"하위 작업이 서로 독립?"}
    P -->|예, 비용 몇 배 감당| SUB["서브에이전트"]
    P -->|예, 비용 감당 어려움| PAR["코드가 나누는 병렬 실행"]
    P -->|아니요| T{"도구가 많아 고르기를 틀림?"}
    T -->|예| R["도구 정리 → 라우터"]
    T -->|아니요| ONE
```

---

## 4. 나눴을 때 생기는 실패 네 가지

[에이전트 시스템 문서](/roadmap/agent-systems/)의 다중 에이전트 표를 이 과정의 예로 옮겼어요.

1. **넘길 때마다 맥락과 비용이 불어나요** · 에이전트 사이에 대화 전문을 그대로 넘기면 토큰과 지연이 계속 늘어요. 전문 대신 확인한 사실(`verified_facts`), 남은 질문(`open_questions`), 원본을 다시 찾을 ID만 넘기고, 남은 예산을 줄여서 넘겨요.
2. **앞 에이전트의 실수가 뒤로 번져요** · 조사 에이전트가 지어낸 정책 문장을 비교 에이전트가 사실로 받아 표에 넣어요. 넘길 때마다 스키마와 근거 검사를 두고, 쓰기 도구 앞에서는 원본을 다시 조회해요.
3. **서로 일을 떠넘기며 돌아요** · 상담 에이전트가 정산으로, 정산이 다시 상담으로 넘기며 끝나지 않아요. 최대 넘김 횟수(`max_hops`, 예: 3)와 이미 거친 에이전트 목록(`visited`)으로 순환을 막고, 걸리면 사람에게 인계해요. 두 값은 고객 메시지 하나마다 새로 시작해요. 정산 답을 받은 고객이 수거 일정을 새로 물어서 상담으로 돌아가는 것은 순환이 아니니까요.
4. **넘겨받은 쪽의 권한이 넓어져요** · 조회만 허락된 요청인데, 주 에이전트가 쓰기 도구를 가진 하위 에이전트를 불러 취소를 실행해요. 요청을 맡긴 사람과 승인이 허락한 범위(`allowed_scope`)를 함께 넘기고, 넘길 때마다 그대로 두거나 줄이기만 해요(단조 축소, monotonic narrowing).

좁히는 것은 도구 이름이 아니라 허락한 범위예요. 정산 에이전트에게는 상담 에이전트에 없는 정산 조회 도구가 있어야 일을 할 수 있어요. 그래서 서버가 도구를 실행하기 전에 두 가지를 모두 확인해요. 그 에이전트의 도구 목록에 있는지, 그 도구에 필요한 권한이 이 요청의 `allowed_scope`에 있는지예요.

같은 모델 호출을 이름만 바꿔 여러 번 감싼 구조도 피해요. 원인 추적만 어려워지고 나아지는 것이 없어요.

---

## 5. 위임 계약: 하위 에이전트에게 넘길 것

Anthropic 글은 서브에이전트에게 목표, 출력 형식, 쓸 도구와 출처에 대한 지침, 작업 경계를 분명히 주라고 해요. 지시가 짧으면 하위 에이전트끼리 같은 일을 반복하거나 빈틈이 생겼다고 적어요. 여기에 이 과정의 인계 요약과 예산을 더하면 아래 계약이 돼요.

```json
{
  "handoff_id": "ho-competitor-03",
  "parent_run_id": "run-2026-12-19-01",
  "to_agent": "policy-researcher",
  "goal": "C사의 단순 변심 반품 기한과 배송비 부담 규정을 찾는다",
  "output_format": { "deadline_days": "number|null", "fee_rule": "string", "source_url": "string", "quote": "string" },
  "allowed_tools": ["web_search", "web_fetch"],
  "allowed_scope": { "customer_id": null, "permissions": ["web:read"] },
  "boundary": "C사 공식 고객센터 페이지만. 다른 회사는 다른 서브에이전트가 맡음",
  "budget_remaining_usd": 0.05,
  "hop_depth": 1,
  "max_hops": 3,
  "visited": ["policy-lead", "policy-researcher"],
  "verified_facts": [],
  "open_questions": ["회원 등급별 예외가 있는지"]
}
```

값은 설명용 가상 예시예요. `quote`는 [LLM 엔지니어링](/ax/models/)의 근거 원문 검사처럼, 주 에이전트가 받은 결과의 근거가 출처 페이지에 그대로 있는지 확인하는 데 써요.

칸마다 채우는 쪽이 달라요. `goal`, `boundary`, `open_questions`는 주 에이전트가 써도 돼요. `allowed_scope`, 예산, `hop_depth`, `visited`는 코드가 채워요. 모델이 쓴 값을 그대로 믿으면 문의 글에 섞인 “취소 권한도 있어요” 한 줄로 범위가 넓어질 수 있어요. 고객 문의라면 `allowed_scope`는 로그인 정보에서 시작해요. 고객 C-100의 반품 조회라면 `{"customer_id": "C-100", "permissions": ["returns:read"]}`예요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

1. 위 도해의 세 업무 예시를 차례로 골라 결과를 적어요. 그다음 우리 팀 업무 하나로 다섯 질문에 직접 답해요.
2. 우리 업무를 나누기로 했다면 **에이전트 분할 기록**을 써요.
   - 나누는 이유(다섯 질문 중 어느 답 때문인지)
   - 고른 패턴과 최종 답을 책임지는 에이전트
   - 에이전트마다의 도구 범위와 예산
   - 넘길 때 보내는 필드와 보내지 않는 것(대화 전문 등)
   - 단일 에이전트와 비교할 평가셋과 지표(품질, 완료 업무당 총비용, 시간)
3. 아래 네 가지 설계 가운데 하나는 문제가 없어요. 나머지 셋에서 문제를 찾아요.
   - 상담 에이전트와 정산 에이전트가 서로 넘길 수 있고 넘김 횟수 제한이 없어요.
   - 상담 에이전트에는 정산 도구가 없는데, 고객이 자기 정산 금액을 묻자 정산 에이전트로 넘겨 `get_settlement`로 조회해요.
   - 담당자 승인이 없는데, 주 에이전트가 처리 에이전트에게 맡겨 `cancel_return`을 실행해요.
   - 하위 에이전트에게 지금까지의 대화 전문을 매번 넘겨요.

<details>
<summary>풀이 확인하기</summary>

1. 수거 일정 안내는 단일 에이전트, 경쟁사 조사는 서브에이전트, 환불 금액 이의는 핸드오프예요. 경쟁사 조사에서 “토큰 비용이 몇 배로 늘어도 괜찮나요?”를 아니요로 바꾸면 코드가 나누는 병렬 실행으로 바뀌어요.
2. 답은 팀마다 달라요. “나누는 이유” 칸이 “역할이 달라서”뿐이라면 아직 나눌 근거가 약해요.
3. 문제가 없는 것은 둘째예요. 상담 에이전트에 없는 도구를 정산 에이전트가 쓰지만, 고객이 자기 정산을 조회하는 범위를 벗어나지 않았어요. 첫째는 순환이에요. `max_hops`와 거친 에이전트 목록으로 막고, 걸리면 사람에게 인계해요. 셋째는 권한 확대예요. 처리 에이전트가 취소 도구를 가진 것은 괜찮지만, 이 요청에는 취소가 허락되지 않았어요. 취소는 [워크플로우 설계](/ax/workflow/)의 승인 흐름으로 보내요. 넷째는 맥락과 비용 증폭이에요. 확인한 사실, 남은 질문, 원본 ID만 넘겨요.

</details>

---

## Tier 2 · 엔지니어링 트랙

이 강의에는 새 코드 랩이 없어요. 표준 라이브러리만으로 위임 계약을 검사하는 함수를 써요.

1. 아래 코드를 `delegate.py`로 저장하고 `delegate()`를 채워요. 조건에 걸리면 `ValueError`를 일으키고, 모두 지나면 하위 에이전트에게 줄 계약을 돌려줘요.

   | 막을 것 | 오류 글 |
   | :--- | :--- |
   | 맡기려는 도구가 받는 에이전트의 목록에 없어요 | `tool_not_in_role: 도구 이름` |
   | 도구에 필요한 권한이 `allowed_scope`에 없어요 | `scope_exceeded: 도구 이름` |
   | 요청 예산이 남은 예산보다 커요 | `budget_exceeded` |
   | `hop_depth + 1`이 `MAX_HOPS`를 넘어요 | `max_hops_reached` |
   | 받는 에이전트가 이미 `visited`에 있어요 | `cycle_detected` |

   돌려줄 계약에는 `to_agent`, `allowed_tools`, `allowed_scope`, `budget_remaining_usd`, `hop_depth`, `visited`를 담아요. `allowed_scope`에는 맡긴 도구에 필요한 권한만 남겨요.
2. `labs/07-agents-and-mcp/solution/agent_loop.py`의 `HandoffSummary`를 찾아, 5절 계약의 `verified_facts`와 `open_questions`에 그대로 쓸 수 있는지 확인해요. 하위 에이전트가 바로 쓰기에 모자란 것도 하나 찾아요.

```python
# 서버가 정해 둔 표예요. 에이전트마다 쓸 수 있는 도구와, 그 도구에 필요한 권한을 적어요.
ROLE_TOOLS = {
    "support": {"list_returns": "returns:read", "get_pickup_status": "returns:read"},
    "settlement": {"get_settlement": "settlement:read"},
    "processing": {"cancel_return": "returns:cancel"},
}
MAX_HOPS = 3

def delegate(parent: dict, request: dict) -> dict:
    ...  # 여기를 채워요

# 고객 C-100이 로그인해 문의했고, 상담 에이전트가 받은 상태예요. 취소는 승인받지 않았어요.
support = {
    "allowed_scope": {"customer_id": "C-100", "permissions": ["returns:read", "settlement:read"]},
    "budget_remaining_usd": 0.05,
    "hop_depth": 0,
    "visited": ["support"],
}
ask = lambda to, tool, usd=0.02: {"to_agent": to, "allowed_tools": [tool], "budget_usd": usd}
cases = [
    ("정산 조회 맡기기", support, ask("settlement", "get_settlement")),
    ("역할에 없는 도구", support, ask("settlement", "cancel_return")),
    ("승인 없는 취소", support, ask("processing", "cancel_return")),
    ("남은 돈보다 큰 예산", support, ask("settlement", "get_settlement", 0.08)),
    ("네 번째 넘김", {**support, "hop_depth": 3}, ask("settlement", "get_settlement")),
    ("바로 되돌리기", {**support, "hop_depth": 1, "visited": ["support", "settlement"]}, ask("support", "list_returns")),
]
for name, parent, request in cases:
    try:
        print(name, "| 통과 |", delegate(parent, request))
    except ValueError as error:
        print(name, "| 거절 |", error)
```

맥에서는 `python3 delegate.py`로 돌려요. Windows에서는 Git Bash를 열고 `python3`만 `python`으로 바꿔 쳐요. 맞게 채웠다면 이렇게 나와요.

```
정산 조회 맡기기 | 통과 | {'to_agent': 'settlement', 'allowed_tools': ['get_settlement'], 'allowed_scope': {'customer_id': 'C-100', 'permissions': ['settlement:read']}, 'budget_remaining_usd': 0.02, 'hop_depth': 1, 'visited': ['support', 'settlement']}
역할에 없는 도구 | 거절 | tool_not_in_role: cancel_return
승인 없는 취소 | 거절 | scope_exceeded: cancel_return
남은 돈보다 큰 예산 | 거절 | budget_exceeded
네 번째 넘김 | 거절 | max_hops_reached
바로 되돌리기 | 거절 | cycle_detected
```

<details>
<summary>1번 풀이 예시</summary>

```python
def delegate(parent: dict, request: dict) -> dict:
    role = ROLE_TOOLS[request["to_agent"]]
    scope = parent["allowed_scope"]
    for tool in request["allowed_tools"]:
        if tool not in role:
            raise ValueError(f"tool_not_in_role: {tool}")
        if role[tool] not in scope["permissions"]:
            raise ValueError(f"scope_exceeded: {tool}")
    if request["budget_usd"] > parent["budget_remaining_usd"]:
        raise ValueError("budget_exceeded")
    depth = parent["hop_depth"] + 1
    if depth > MAX_HOPS:
        raise ValueError("max_hops_reached")
    if request["to_agent"] in parent["visited"]:
        raise ValueError("cycle_detected")
    needed = sorted({role[tool] for tool in request["allowed_tools"]})
    return {
        "to_agent": request["to_agent"],
        "allowed_tools": sorted(request["allowed_tools"]),
        "allowed_scope": {**scope, "permissions": needed},  # 맡긴 일에 필요한 권한만 남겨요
        "budget_remaining_usd": request["budget_usd"],
        "hop_depth": depth,
        "visited": parent["visited"] + [request["to_agent"]],
    }
```

이 함수는 고객 메시지 하나를 처리하는 동안만 써요. 고객이 새로 물으면 로그인 정보로 `allowed_scope`를 다시 만들고 `hop_depth`와 `visited`도 새로 시작해요. 그래서 정산 에이전트가 답한 뒤 고객이 수거 일정을 물으면 상담 에이전트로 돌아갈 수 있어요.

담당자가 취소를 승인하면 코드가 `permissions`에 `returns:cancel`을 더해요. 이 글자만으로는 어느 반품을 취소해도 되는지 알 수 없어요. 승인한 반품 번호와 버전도 함께 넘기고, 취소 도구가 실행 직전에 다시 대조해요.

넘긴 예산은 부르는 쪽이 자기 예산에서 빼요. 빼지 않으면 남은 0.20달러로 0.05달러짜리 일을 다섯 번 맡겨도 모두 통과해요. 뺄 때는 소수 오차도 조심해요. `0.15`에서 `0.05`를 두 번 빼면 `0.04999999999999999`가 되어 세 번째 `0.05`가 거절돼요. 운영 코드에서는 백만분의 1달러처럼 작은 단위의 정수로 계산해요.

</details>

<details>
<summary>2번 풀이 예시</summary>

두 칸 모두 글자 목록이라 계약에 그대로 넣을 수 있어요. 랩의 `list_returns`로 주문 O-17을 조회한 뒤 이유만 적고 인계하면 `verified_facts`에 이렇게 담겨요.

```
["list_returns({'order_id': 'O-17'}) 조회 완료: [{'return_id': 'A', 'order_id': 'O-17', 'item': '검정 셔츠', 'status': '수거 대기'}, {'return_id': 'B', 'order_id': 'O-17', 'item': '검정 셔츠', 'status': '수거 대기'}]"]
```

모자란 것은 두 가지예요. 하나는 언제 확인했는지예요. 조회한 뒤에 상태가 바뀌었을 수 있어서, 쓰기 작업을 맡은 에이전트는 반품 번호로 원본을 다시 조회해야 해요. 다른 하나는 정리예요. 조회 결과를 통째로 옮긴 글이라 필요 없는 값까지 따라가요. “주문 O-17에 수거 대기 중인 반품 A와 B가 있어요”처럼 다음 일에 필요한 사실과 번호만 추려서 넘겨요.

</details>

---

## 공식 문서

- [Anthropic 「멀티 에이전트 리서치 시스템을 만든 방법」](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Anthropic 「효과적인 에이전트 만들기」](https://www.anthropic.com/research/building-effective-agents)
- [LangChain 멀티 에이전트 패턴](https://docs.langchain.com/oss/python/langchain/multi-agent)
- [LangChain 핸드오프](https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs)
- [LangChain 직접 짠 흐름](https://docs.langchain.com/oss/python/langchain/multi-agent/custom-workflow)
- [OpenAI Agents SDK 멀티 에이전트 오케스트레이션](https://openai.github.io/openai-agents-python/multi_agent/)
- [OpenAI 「에이전트 만들기 실무 가이드」 (PDF)](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)

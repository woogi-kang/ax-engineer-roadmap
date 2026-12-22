## 상담 앱의 토큰을 회수하면 반품 조회도 바로 멈출까요?

AX Desk 상담 앱은 반품 MCP 서버의 `list_returns`를 불러 주문 `O-17`의 반품 `A`와 `B`를 보여 줘요. MCP(Model Context Protocol)는 도구 연결 규약이에요. 모델 앱이 외부 도구를 같은 방식으로 부르게 해 줘요. 이 반품 조회 서버는 저장소의 `labs/07-agents-and-mcp`에 있고, 뒤에 나오는 「AI 에이전트와 도구 호출」에서 직접 만들어요. 여기서는 완성된 서버를 상담 앱과 안전하게 잇는 쪽만 봐요.

이 서버는 주문의 주인과 호출한 고객이 다르면 오류 코드 `-32003 forbidden`으로 막아요. 그런데 호출한 고객이 누구인지는 상담 앱이 넘긴 `caller_customer_id` 값을 그대로 믿어요.

호출자와 토큰 상태를 바꿔 가며 `O-17`과 `O-99`를 조회해 보세요. 토큰을 회수한 뒤 같은 버튼을 다시 눌러 보고, 감사 로그에 어떤 줄이 쌓이는지도 확인해요. 도해의 토큰과 계정 이름은 가상 예시예요. 토큰 회수도 브라우저 안에서 흉내만 내요. 반품 MCP 서버 앞에서 회수를 확인하는 코드는 Tier 2에 있어요.

<!-- visual -->

도해의 서버는 처음에 호출이 올 때마다 회수 목록을 봐서 토큰을 회수하자마자 막혀요. ‘확인 결과 저장’을 5분이나 15분으로 바꾸면 회수한 뒤에도 그 시간만큼 호출이 통과해요. 몇 건이 통과하는지는 4절에서 세어 봐요.

토큰이 없으면 서버는 호출자가 누구인지부터 알 수 없어요. 누구인지 확인하는 일을 인증(authentication), 그 호출자가 이 주문을 봐도 되는지 판단하는 일을 인가(authorization)라고 해요. 인증이 빠지면 인가 검사는 호출자가 스스로 적어 낸 이름을 믿는 검사가 돼요. 이 강의에서는 두 시스템을 잇는 가장 작은 연결 하나에 인증부터 감사 로그까지 모두 넣어 봐요. Tier 2에서는 토큰을 확인하고 회수를 막는 짧은 코드를 돌려요.

---

## 1. 시스템을 연결할 때 자주 생기는 실패

1. **인가만 있고 인증이 없어요.** 저장소의 캡스톤 앱은 `X-AX-Role` 헤더에 적힌 역할로 문서 범위와 감사 로그 조회를 나눠요. 헤더는 호출자가 직접 적는 값이라 누구든 `exec`를 적을 수 있어요. 코드 주석도 이 방식이 로컬 시연용이고 운영용 SSO·OIDC·JWT(통합 로그인과 서명된 토큰 방식) 인증을 대신하지 않는다고 밝혀요.
2. **한 사람의 개인 계정에 연결이 묶여요.** 담당자 개인 키로 연결을 만들면 데모는 빨리 돌아가요. 그 사람이 휴가를 가거나 퇴사하면 연결이 끊기고, 감사 로그에는 고객 대신 담당자 한 사람만 남아요. [역량 체계](/roadmap/competency-map/)는 이 상태를 소프트웨어와 통합 영역의 실패 대응 항목으로 꼽아요.
3. **시크릿이 코드와 기록에 남아요.** 시크릿(secret)은 API 키, 접근 토큰, 데이터베이스 비밀번호처럼 시스템에 접근하는 비밀 값이에요. 이 값을 코드나 설정 파일에 적어 저장소에 올리거나, 오류 로그와 프롬프트에 그대로 남기는 사고가 자주 생겨요.
4. **권한을 회수해도 바로 막히지 않아요.** 토큰 확인 결과를 오래 저장해 두거나 승인 시점의 권한으로 실행까지 끝내면, 회수한 권한으로 한동안 호출이 계속 통과해요. 로드맵의 셋째 실습 프로젝트인 [샌드박스 통합 프로젝트](/roadmap/03-sandbox-integration/)는 실제 고객과 떨어진 시험 환경에서 두 시스템을 잇는 과제인데, 실행 직전의 권한으로 다시 판정하라고 요구해요.

---

## 2. 인증과 인가, 서비스 계정과 위임 권한

두 질문은 확인하는 시점과 근거가 달라요. 한 번에 섞어서 판단하면 어느 쪽이 빠졌는지 찾기 어려워요.

| 구분 | 묻는 질문 | 근거 | 반품 MCP 서버 예 |
| :--- | :--- | :--- | :--- |
| 인증 | 이 호출은 누가 보냈나요? | 토큰의 발급처, 만료, 대상 서버, 회수 여부 | 상담 앱 토큰이 유효하고 회수 목록에 없나요? |
| 인가 | 이 호출자가 이 대상에 이 행동을 해도 되나요? | 소유권, 역할, 허용 범위 | 위임받은 고객 `C-100`이 `O-17`의 주인인가요? |

시스템과 시스템을 이을 때는 호출 주체를 정해야 해요. 사람 대신 프로그램에 발급하는 계정을 서비스 계정이라고 해요.

| 호출 주체 | 장점 | 한계 | 쓸 만한 곳 |
| :--- | :--- | :--- | :--- |
| 담당자 개인 계정 | 바로 만들 수 있어요 | 사람이 바뀌면 연결이 끊기고, 권한이 그 사람만큼 넓어요 | 혼자 하는 일회성 탐색까지만 |
| 서비스 계정 단독 | 팀이 소유하고 교체할 수 있어요 | 고객 구분 없이 모든 주문을 볼 수 있으면 서버의 소유권 검사가 무력해져요 | 고객과 무관한 규정 조회(`get_policy_summary`) |
| 서비스 계정과 사용자 위임 | 프로그램이 호출하지만 고객 한 명의 범위로 좁혀져요 | 위임 정보를 토큰에 담고 서버가 검증해야 해요 | 고객별 주문·반품 조회 |

```mermaid
flowchart TD
    APP["상담 앱 (서비스 계정 svc-ax-desk)"] -->|"토큰: 고객 C-100 위임 · 주문 읽기"| AUTHN{"1. 인증\n발급처 · 만료 · 대상 서버 · 회수 여부"}
    AUTHN -->|실패| DENY["거부 · 도구 실행 안 함"]
    AUTHN -->|통과| AUTHZ{"2. 인가\n주문 주인 == 위임 고객"}
    AUTHZ -->|"다른 고객 (-32003)"| DENY
    AUTHZ -->|통과| RUN["3. list_returns 실행"]
    RUN --> LOG["감사 로그\n호출자 · 대상 · 판정 · 사유"]
    DENY --> LOG
```

MCP 사양은 HTTP 기반 연결에서 OAuth 2.1 방식의 접근 토큰을 쓰는 인가 절차를 정해 둬요. OAuth 2.1은 비밀번호를 넘기지 않고, 권한 범위가 정해진 접근 토큰을 발급받아 쓰게 하는 인가 방식이에요. 널리 쓰이는 OAuth 2.0을 정리한 개정안으로, 아직 IETF 초안 단계예요. 사양에 따르면 인가 지원은 선택 사항이에요. 지원한다면 서버는 토큰이 자기 서버용으로 발급됐는지 확인하고, 유효하지 않거나 만료된 토큰에는 HTTP 401을 돌려줘요. 로컬 표준 입출력(stdio)으로 연결할 때는 이 절차 대신 실행 환경에서 인증 정보를 받으라고 적혀 있어요(확인일: 2026-12-19).

---

## 3. 시크릿을 팀 소유로 옮기는 연결 명세서

개인 계정 의존을 없애려면 연결마다 누가 호출하고 시크릿을 어디에 두는지 문서로 고정해요. 아래 표는 상담 앱과 반품 MCP 서버를 잇는 연결 명세서 예시예요. 값은 가상 예시예요.

| 항목 | 채울 내용 | 상담 앱과 반품 MCP 서버 예 |
| :--- | :--- | :--- |
| 연결 이름 | 호출하는 쪽과 받는 쪽 | 상담 앱의 반품 조회 |
| 호출 주체 | 서비스 계정 이름과 소유 팀 | `svc-ax-desk` · CS 운영팀 |
| 위임 방식 | 누구의 범위로 좁히는지 | 로그인한 고객 한 명 |
| 허용 범위 | 도구와 행동 | `list_returns`, `get_pickup_status` 읽기만 |
| 시크릿 위치 | 저장 장소와 읽을 수 있는 대상 | 실행 환경의 시크릿 저장소, 상담 앱 서버만 읽기 |
| 교체와 회수 | 주기, 회수 담당자, 회수 뒤 막히는 시점 | 90일마다 교체, 회수는 보안 담당자, 다음 호출부터 거부 |
| 테스트 분리 | 테스트와 실제 계정·시크릿 | 샌드박스 전용 서비스 계정을 따로 발급 |
| 감사 로그 필드 | 남길 것과 남기지 않을 것 | 호출자, 위임 고객, 도구, 대상, 판정, 사유 · 토큰 값과 고객 원문은 제외 |
| 실패 시 동작 | 인증·인가 실패 때 할 일 | 도구 실행 없이 담당자 인계 |

시크릿을 다룰 때는 세 가지를 지켜요.

- 코드, 저장소, 프롬프트, 로그에 시크릿 값을 두지 않아요. 저장소에는 값이 빠진 설정 예시만 올려요.
- 시크릿은 사람이 아니라 팀이 소유해요. 담당자가 바뀌어도 교체와 회수를 할 수 있어야 해요.
- 감사 로그에는 토큰 값 대신 토큰 ID나 서비스 계정 이름을 남겨요. 뒤에 나오는 「[기업 환경과 보안](/ax/enterprise/)」에서도 로그인 토큰을 운영 로그에 남기지 않는 같은 원칙을 다뤄요.

---

## 4. 얇은 수직 슬라이스와 판정 기준

수직 슬라이스(vertical slice)는 화면부터 원본 데이터까지 한 기능을 끝까지 관통하는 가장 작은 단위예요. 모든 도구에 인증을 한꺼번에 붙이지 않아요. 상담 앱에서 `list_returns` 하나를 골라 인증, 인가, 실패 처리, 감사 로그까지 먼저 완성해요.

아래 다섯 시나리오를 모두 재현해야 슬라이스가 끝났다고 봐요. 판정 표기는 도해와 같은 가상 예시예요.

| 시나리오 | 기대 동작 | 감사 로그 판정 |
| :--- | :--- | :--- |
| 토큰 없이 `O-17` 조회 | 도구 실행 없이 거부 | `DENY unauthenticated` |
| 상담 앱 토큰으로 `O-17` 조회 | 반품 `A`, `B` 반환 | `ALLOW` |
| 상담 앱 토큰으로 `O-99` 조회 | 소유권 검사에서 거부 | `DENY -32003 forbidden` |
| 토큰 회수 뒤 `O-17` 다시 조회 | 다음 호출부터 거부 | `DENY token_revoked` |
| 담당자 개인 키로 `O-17` 조회 | 결과가 나와도 연결 명세서 위반으로 배포 중단 | `ALLOW (personal_key)` |

개인 키로 `O-99`를 조회하면 다른 고객의 반품까지 열려요. 도해는 이 줄을 `ALLOW (personal_key · 다른 고객)`으로 따로 남겨요. 표의 어느 시나리오보다 위험해서, 발견하면 바로 키를 회수해요.

감사 로그 한 줄은 아래처럼 써요. 토큰 값과 고객 문의 원문은 넣지 않아요.

```text
2026-07-02T10:04:12+09:00 call-4 caller=svc-ax-desk on_behalf=C-100 tool=list_returns target=O-17 DENY token_revoked
```

회수가 늦게 반영되는 구간은 숫자로 확인해요. 가상 예시로, 상담 앱이 시간당 120건을 호출하고 서버가 토큰 확인 결과를 15분 동안 저장해 둔다고 해 봐요. 회수 직후 최대 15분 동안 분당 2건씩, 최대 30건이 옛 권한으로 통과할 수 있어요.

| 확인 결과 저장 시간 | 회수한 뒤 막히기까지 | 그동안 통과하는 호출 |
| :--- | :--- | ---: |
| 저장하지 않고 호출마다 확인 | 다음 호출부터 막힘 | 0건 |
| 5분 | 최대 5분 | 최대 10건 |
| 15분 | 최대 15분 | 최대 30건 |

이 숫자가 허용 범위를 넘으면 저장 시간을 줄이거나 회수 목록을 호출마다 확인해요. 맨 위 질문에 답하면, 토큰을 회수해도 서버가 확인 결과를 저장해 둔 시간만큼은 반품 조회가 계속돼요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·PM·보안 담당자·운영 담당자는 아래 순서로 연결 하나의 명세서와 시험표를 만들어요.

1. 위 도해에서 4절의 다섯 시나리오를 차례로 실행하고, 감사 로그 다섯 줄을 옮겨 적어요.
2. 팀이 쓰는 연결 하나를 골라 3절의 연결 명세서 아홉 칸을 채워요. 모르는 칸은 비워 두고 누구에게 물을지 적어요.
3. 그 연결이 지금 누구의 계정으로 돌고 있는지 확인해요. 개인 계정이면 서비스 계정으로 옮기는 데 필요한 승인자와 순서를 적어요.
4. 회수 시험을 설계해요. 누가 회수하고, 회수 뒤 몇 분 안에 몇 건까지 통과를 허용하는지 숫자로 적어요.
5. 권한 회수와 부분 성공을 다루는 시험 항목은 [**샌드박스 통합 프로젝트**](/roadmap/03-sandbox-integration/)의 표와 맞춰 봐요. 모델과 도구 사이의 권한 경계는 [데이터 전송 범위와 도구 권한 나누기](/tips/harness/security/)에서 이어서 봐요.

<details>
<summary>풀이 확인하기</summary>

1. 다섯 줄의 판정은 `DENY unauthenticated`, `ALLOW`, `DENY -32003 forbidden`, `DENY token_revoked`, `ALLOW (personal_key)` 순서예요. 마지막 줄은 결과가 나왔지만 실패로 판정해요. 로그에 고객이 아니라 담당자 한 사람만 남기 때문이에요.
2. 명세서에서 가장 자주 비는 칸은 ‘교체와 회수’와 ‘테스트 분리’예요. 이 두 칸이 비어 있으면 샌드박스 단계로 넘어가지 않아요.
3. 개인 계정에서 옮길 때는 먼저 서비스 계정을 발급하고, 두 계정을 함께 둔 채 서비스 계정으로 같은 결과가 나오는지 확인해요. 그다음 개인 키를 회수하고 회수 시험을 한 번 더 해요.
4. 예를 들어 ‘보안 담당자가 회수하고, 다음 호출부터 0건 통과’처럼 적어요. 토큰 확인 결과를 저장해 둔다면 저장 시간과 호출량으로 최대 통과 건수를 계산해 적어요. 4절의 가상 예시라면 30건이에요.
5. 샌드박스 통합 프로젝트는 ‘승인 뒤 서비스 권한 회수’ 상황에서 실행 직전의 권한으로 판정하고, 권한 회수와 차단 시각을 증거로 남기라고 해요. 내 시험표에 이 두 시각을 적는 칸이 있는지 확인해요.

</details>

---

## Tier 2 · 엔지니어링 트랙

이 강의에는 새 코드 랩과 테스트가 없어요. 토큰 확인을 붙인 짧은 예제를 돌려 본 다음, 저장소의 코드에서 같은 확인을 어디에 넣을지 설계해요.

### 토큰 확인을 붙여 돌려 보기

`labs/07-agents-and-mcp/solution/token_slice.py`라는 새 파일에 아래 코드를 넣어요. 같은 폴더의 `mcp_server.py`는 고치지 않아요. 호출은 토큰 표를 먼저 거치고, 통과했을 때만 서버에 위임 고객 ID를 넘겨요.

```python
from mcp_server import MCPServer

SERVER = MCPServer()
OWNERS = {"O-17": "C-100", "O-99": "C-200"}
TOKENS = {
    "tok-app": {"caller": "svc-ax-desk", "customer": "C-100", "revoked": False},
    "key-kim": {"caller": "personal-kim", "customer": "*", "revoked": False},
}


def verify(token):
    record = TOKENS.get(token)
    if record is None:
        return None, "DENY unauthenticated"
    if record["revoked"]:
        return record, "DENY token_revoked"
    return record, "ALLOW"


def list_returns(token, order_id):
    record, decision = verify(token)
    if decision == "ALLOW":
        personal = record["customer"] == "*"
        customer = OWNERS[order_id] if personal else record["customer"]
        reply = SERVER.handle_request(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
             "params": {"name": "list_returns", "arguments": {"order_id": order_id}}},
            caller_customer_id=customer,
        )
        if "error" in reply:
            decision = f"DENY {reply['error']['code']} forbidden"
        elif personal:
            decision = "ALLOW (personal_key)"
    caller, customer = (record["caller"], record["customer"]) if record else ("-", "-")
    print(f"caller={caller} on_behalf={customer} tool=list_returns target={order_id} {decision}")


list_returns(None, "O-17")
list_returns("tok-app", "O-17")
list_returns("tok-app", "O-99")
TOKENS["tok-app"]["revoked"] = True
list_returns("tok-app", "O-17")
list_returns("key-kim", "O-17")
```

`verify`가 인증이고, `handle_request` 안의 소유권 검사가 인가예요. 상담 앱은 토큰만 넘겨요. 고객 ID는 서버 쪽 토큰 표에서 꺼내니까 앱이 다른 고객의 ID를 적어 보낼 자리가 없어요. `key-kim`은 고객이 정해지지 않은 담당자 개인 키라서 주문 주인이 누구든 통과시켜요.

아래쪽 다섯 호출은 4절의 다섯 시나리오와 같은 순서예요. 두 번째와 네 번째는 같은 토큰으로 같은 주문을 조회해요. 다섯 줄의 판정을 먼저 적고 실행해 보세요.

```bash
cd labs
python3 07-agents-and-mcp/solution/token_slice.py
```

<details>
<summary>실행 결과와 풀이</summary>

```text
caller=- on_behalf=- tool=list_returns target=O-17 DENY unauthenticated
caller=svc-ax-desk on_behalf=C-100 tool=list_returns target=O-17 ALLOW
caller=svc-ax-desk on_behalf=C-100 tool=list_returns target=O-99 DENY -32003 forbidden
caller=svc-ax-desk on_behalf=C-100 tool=list_returns target=O-17 DENY token_revoked
caller=personal-kim on_behalf=* tool=list_returns target=O-17 ALLOW (personal_key)
```

세 번째 줄만 서버의 소유권 검사가 막았어요. 첫 번째와 네 번째는 서버에 가기 전에 `verify`에서 멈췄어요. 로그에는 토큰 값(`tok-app`)을 찍지 않고 계정 이름만 남겼어요.

`verify`에서 `if record["revoked"]:`로 시작하는 두 줄을 지우고 다시 돌리면 네 번째 줄이 `ALLOW`로 바뀌어요. 회수했다고 표에 적어도 확인하는 코드가 없으면 막히지 않아요. 마지막에 `list_returns("key-kim", "O-99")`를 더하면 `ALLOW (personal_key)`가 나와요. 개인 키 하나로 다른 고객의 반품까지 열린 거예요.

</details>

실제 서비스에서는 토큰 표에 토큰 값을 그대로 두지 않아요. 토큰의 서명과 발급처, 만료, 대상 서버를 함께 확인하고, 회수 여부는 토큰 ID로 찾아요. 이 예제는 회수 확인과 위임 고객 ID를 꺼내는 자리만 보여 줘요.

### 읽을 코드와 짚을 위치

- `labs/07-agents-and-mcp/solution/mcp_server.py`의 `MCPServer.handle_request(request, *, caller_customer_id)`: 소유권 검사(`order["customer_id"] != caller_customer_id`일 때 `-32003`)는 있지만 `caller_customer_id`가 진짜인지는 확인하지 않아요. 토큰을 받아 위임 고객 ID로 바꾸는 단계를 `tools/call` 처리 앞에 넣을 자리를 찾아요. `tools/list`도 막을지 정해요.
- `labs/07-agents-and-mcp/solution/agent_loop.py`의 `AgentController.run(customer_id=...)`: 서버를 부를 때 `caller_customer_id=customer_id`를 그대로 넘겨요. 이 값을 토큰으로 바꾸면 무엇이 달라지는지 적어요. 에이전트 루프는 뒤에 나오는 「AI 에이전트와 도구 호출」에서 배우니 여기서는 고객 ID를 넘기는 줄만 봐요. 지금은 인증 실패도 `server_error`라는 중단 사유(`stop_reason`)로 담당자에게 넘어가요. 인증 실패를 다른 이름으로 나눌지 정해요.
- 같은 파일의 `ToolCallAudit`: `step`, `name`, `arguments`, `status`, `result`, `cost_usd`만 있고 호출자 필드가 없어요. 토큰 값이 아닌 호출자 이름을 넣을 필드를 설계해요.
- `labs/09-enterprise-security/solution/security_gateway.py`: 뒤에 나오는 「기업 환경과 보안」의 실습 코드인데, 여기서는 아래 세 곳만 먼저 봐요. `UserContext(user_id, roles)`의 `roles`를 누가 채우는지 확인해요. `RBACResponseCache.get`이 캐시를 꺼낼 때마다 현재 역할을 다시 확인하는 방식은 토큰 회수 확인에도 그대로 쓸 수 있어요. `AuditRecord`에는 토큰이나 원문 없이 판정과 사유만 남는다는 점도 확인해요.
- `capstone/app/main.py`: `_resolve_role`이 `X-AX-Role` 헤더나 `role` 파라미터를 그대로 역할로 받아요. `/api/audit-logs`는 이 값이 `legal`, `exec`, `admin`이면 열려요. 토큰 검증이 들어갈 자리가 `_resolve_role` 앞이라는 것과, `db.add_audit_log(actor_role=...)`가 사람이 아닌 역할만 남긴다는 점을 적어요.

### 직접 해 볼 것

1. 위 다섯 위치마다 ‘지금 믿는 값’, ‘그 값을 넣는 쪽’, ‘바꿀 위치’를 한 줄씩 적어요.
2. 확인 결과를 저장하면 회수한 뒤 몇 건이 통과하는지 코드로 세어 봐요. 회수 직전에 확인 결과를 저장했고 그 뒤로 분당 2건씩 호출한다고 두고, 저장 시간 0분·5분·15분의 건수를 4절 표와 맞춰요. 저장소에는 이 시나리오용 테스트가 없어요.
3. 원본 `labs/07-agents-and-mcp/tests/`의 9개 테스트는 지금 `caller_customer_id` 시그니처를 기준으로 써 있어요. 시그니처를 바꾸면 이 테스트도 함께 고쳐야 해요. 바꾸기 전과 후에 `labs` 폴더에서 `pytest 07-agents-and-mcp/tests`를 실행해 기존 동작이 유지되는지 확인해요.

<details>
<summary>2번 풀이 확인하기</summary>

```python
def passed_after_revoke(ttl_min):
    checked_at = 0.0
    minute = 0.0
    passed = 0
    while minute - checked_at < ttl_min:
        passed += 1
        minute += 0.5
    return passed


for ttl in (0, 5, 15):
    print(f"저장 {ttl}분: 회수 뒤 {passed_after_revoke(ttl)}건 통과")
```

```text
저장 0분: 회수 뒤 0건 통과
저장 5분: 회수 뒤 10건 통과
저장 15분: 회수 뒤 30건 통과
```

30초마다 한 번씩 호출이 온다고 세었어요. 저장한 지 `ttl_min`분이 지나면 표를 다시 보니까 그때부터 막혀요. 회수 직전에 저장한 경우가 가장 오래 통과해서, 이 숫자를 최대 통과 건수로 적어요.

</details>

---

## 공식 문서

- [MCP 사양의 인가 절차](https://modelcontextprotocol.io/specification/latest/basic/authorization)
- [OWASP의 인가 구현 지침](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP의 시크릿 관리 지침](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [소프트웨어와 API 기초](/roadmap/software-and-api/)

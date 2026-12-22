## 검토가 끝난 뒤 초안이 바뀌면 어떻게 할까요?

상담원이 “앱에서 반품을 신청해 주세요”라는 초안을 승인했어요. 그 직후 모델이 “반품을 접수했어요”로 바꿨어요. 문의 번호는 그대로예요. 이 문장도 승인한 걸까요?

승인은 **누구에게 어떤 문장을 보낼지** 확인하는 절차예요. 문의 번호에 `approved = true`만 남기면 어떤 문장을 확인했는지 알 수 없어요. 초안이 바뀌면 이전 승인을 무효로 처리해요.

## 한 건이 지나가는 순서를 정해요

조회와 초안 작성을 각각 다른 에이전트에게 맡겨도 되지만, 이 쇼핑몰은 반품 안내 문구가 한 가지뿐이에요. 분류만 모델에 맡기고 나머지는 코드로 처리해 봐요.

1. **접수 프로그램**이 문의 번호와 수신 대상을 정해요. 원문을 어디까지 전달할 수 있는지도 확인해요.
2. **분류 모델**이 ‘안내’ 또는 ‘검토’를 제안해요. 응답이 없거나 다른 값이 오면 담당자가 직접 읽어요.
3. **초안 작성 프로그램**이 ‘안내’에만 승인된 문구를 붙여요. ‘검토’에서는 고객용 문구를 비워요.
4. **상담원**이 원문과 초안을 대조해요. ‘검토’ 건은 별도로 처리하고 ‘안내’ 건은 수신 대상과 문구를 확인해 승인해요.
5. **발송 서비스**가 승인 기록과 현재 초안을 다시 대조해요. 실습에서는 이 단계의 판단까지만 계산해요.

이 순서에서는 모델이 문구를 쓰지 않아서 첫 장면 같은 일이 줄어요. 그래도 승인과 발송 사이에 담당자가 정책 문구를 고치거나 수신 대상이 바뀔 수 있어요. 그래서 5번의 대조는 그대로 둬요.

## 승인 범위를 코드로 확인해요

승인 기록은 담당자가 승인한 시점의 값을 별도로 저장해요. 아래 코드는 가상의 기록 두 개를 비교해요. 네트워크를 사용하지 않아요. `check.py`로 저장하고 `uv run check.py`로 실행해요.

```python
def check(draft, approved, sent):
    if draft["kind"] != "안내" or not draft["text"].strip():
        return "담당자 검토"
    if approved is None or draft != approved:
        return "승인 필요"
    if draft["ticket"] in sent:
        return "이미 발송"
    return "발송 조건 충족"

draft = {
    "ticket": "R08", "recipient": "고객 가", "revision": 1,
    "kind": "안내", "text": "앱에서 내 주문을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요."
}
approved = draft.copy()
print(check(draft, approved, set()))
print(check(draft, approved, {"R08"}))
draft.update(revision=2, text="앱에서 내 주문을 열고 상품을 선택한 뒤 ‘교환·반품 신청’을 눌러 주세요.")
print(check(draft, approved, set()))
```

순서대로 `발송 조건 충족`, `이미 발송`, `승인 필요`가 나와요. 마지막은 상담원이 승인한 뒤에 정책 담당자가 메뉴 이름을 고친 경우예요. 새 문구가 맞더라도 상담원이 확인한 문장이 아니니 다시 승인받아요.

`approved = draft.copy()`를 `approved = draft`로 바꾸면 두 변수가 같은 딕셔너리를 가리켜요. 세 줄이 어떻게 나올지 먼저 적은 뒤 다시 실행해요.

<details>
<summary>풀이 보기</summary>

```text
발송 조건 충족
이미 발송
발송 조건 충족
```

마지막 줄이 `승인 필요`에서 `발송 조건 충족`으로 바뀌어요. 승인 기록이 현재 초안을 그대로 가리키니 초안을 고치면 승인 기록도 함께 바뀌고, 둘은 언제나 같아요. 아무도 확인하지 않은 문장이 승인된 것처럼 통과해요. 승인 기록은 승인한 순간의 값을 복사해서 따로 저장해야 해요.

</details>

같은 장면을 화면에서 눌러 보려면 [승인과 재시도 안전하게 처리하기](/ax/projects/approval/#practice)의 세 번째 실습을 열어요.

위 코드는 문의마다 첫 안내 한 번만 다뤄요. 운영할 때는 발송 요청마다 고유 번호를 만들고 재시도 때도 같은 번호를 써요. 동시에 두 요청이 와도 한 건만 처리하도록 저장소에서 중복 등록을 막아요. 발송 도중 응답이 끊겼다면 먼저 전송 이력을 확인해요.

## 도구가 실행되기 전에 훅을 걸어요

> 확인일: 2026-12-22 · 훅 이름(`PreToolUse`), 설정 파일 경로(`.claude/settings.json`)와 도구 이름 형식은 이 날짜 기준이에요. 도구 버전에 따라 달라질 수 있으니 옮겨 쓰기 전에 아래 공식 문서를 다시 확인해요.

훅은 특정 사건이 일어날 때 실행하는 코드예요. 초안 작성 단계에서 발송 도구를 호출하려는 순간에 멈추려면 호출 전 훅인 `PreToolUse`를 써요. 호출 후에 검사하면 이미 고객이 메시지를 받았을 수 있어요.

MCP는 모델에 외부 도구를 연결하는 규격이에요. 처음이라면 도구 호출과 MCP 2강 [MCP는 왜 생겼나](/chapters/154-mcp-why/)를 먼저 봐요. Claude Code는 MCP 도구를 `mcp__서버__도구` 모양의 이름으로 불러요. `training` 서버의 `send_reply` 도구라면 `mcp__training__send_reply`예요.

훅의 `matcher`에는 어떤 도구에서 훅을 돌릴지 적어요. 글자, 숫자, `_`처럼 이름에 쓰는 문자만 있으면 이름 전체가 같을 때만 걸려요. `^`나 `.*` 같은 기호가 들어가면 정규식으로 읽어요. 정규식은 이름의 일부만 맞아도 걸리니, 앞에 `^`, 끝에 `$`를 붙여 처음부터 끝까지 똑같은 이름만 고르게 해요. 플러그인에 들어 있는 서버는 이름이 `mcp__plugin_플러그인_서버__도구`로 달라져요. 서버 이름만 보고 적으면 걸리지 않아요.

다음은 Claude Code의 프로젝트 설정 파일 `.claude/settings.json`에 넣는 예시예요. 가상의 MCP 서버 `training`이 제공하는 `send_reply` 도구만 골라요. macOS나 Linux의 셸, Windows의 Git Bash에서 실행하는 명령은 거부 사유를 출력하고 종료해요.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "^mcp__training__send_reply$",
        "hooks": [
          {
            "type": "command",
            "command": "echo 'Draft only. Sending is disabled.' >&2 && exit 2"
          }
        ]
      }
    ]
  }
}
```

이 훅의 종료 코드 `2`는 해당 호출을 막아요. `1` 같은 다른 번호로 끝나거나 훅이 시작되지 못하면 오류만 남고 도구는 그대로 실행돼요. 훅이 실패했을 때도 막으려면 `"type"` 옆에 `"onFailure": "block"`을 함께 적어요. `mcp__training__read_policy`는 이름이 달라 이 규칙에 걸리지 않아요. 다른 이름으로 발송할 수 있는 도구도 그냥 지나쳐요. 그래서 발송 권한은 초안 작성 계정에서 빼고 승인된 건을 처리하는 별도 서비스에만 줘요.

### 정말 막는지 시험해요

`training` 서버는 실제로 없어요. 훅은 그 이름의 도구를 부를 때만 돌기 때문에, 설정을 붙여 넣기만 해서는 아무 일도 일어나지 않아요. `matcher`를 한 글자 틀려도 오류가 나지 않아요. 그래서 세 가지를 나눠 확인해요.

**1. 명령이 종료 코드 2로 끝나는지** 봐요. 설정의 `command`에 적은 명령을 터미널에서 따로 돌려요.

```bash
bash -c "echo 'Draft only. Sending is disabled.' >&2 && exit 2"
echo $?
```

거부 사유가 나오고 이어서 `2`가 나와야 해요.

**2. 훅이 등록됐는지** 봐요. 빈 연습 폴더에 `.claude/settings.json`을 만들어 위 JSON을 저장하고, 그 폴더에서 Claude Code를 연 다음 `/hooks`를 입력해요. `PreToolUse`에서 방금 넣은 훅이 보이면 등록된 거예요. 훅을 고르면 실행할 명령과 설정 파일의 경로가 나와요. 여기서는 보기만 하고, 고칠 때는 설정 파일을 열어요.

**3. 어떤 이름이 걸리는지** 맞혀 봐요. 아래 네 도구 가운데 이 훅이 막는 것을 골라요.

- `mcp__training__send_reply`
- `mcp__training__read_policy`
- `mcp__training__send_reply_v2`
- `mcp__mail__send`

<details>
<summary>풀이 보기</summary>

`mcp__training__send_reply` 하나만 막혀요. `read_policy`는 읽기 도구라 지나가도 괜찮아요. 나머지 둘은 고객에게 메시지를 보낼 수 있는데도 지나가요. `send_reply_v2`는 `$` 때문에 끝이 맞지 않고, `mcp__mail__send`는 서버 이름부터 달라요.

`matcher`를 `^mcp__training__send.*`로 넓히면 `send_reply_v2`도 막히지만 `mcp__mail__send`는 여전히 지나가요. 새 발송 도구가 생길 때마다 이름을 쫓아가기는 어려워요. 그래서 훅은 한 번 더 거르는 장치로 두고, 발송 권한 자체를 초안 작성 계정에서 빼요.

</details>

에이전트가 도구를 부르다가 훅에 막히는 장면은 AI 에이전트와 하네스 3강 [하네스 2: 스킬·훅·권한·MCP](/chapters/167-harness-skills-hooks/) 실습에서 볼 수 있어요. 거기서는 `rm -rf`를 막는 훅을 써요.

### 다른 도구로 옮길 때는 막는 방법부터 봐요

Codex와 Google Antigravity에서도 `PreToolUse`를 지원해요. 하지만 막는 방법이 달라요. 위 훅을 이름만 바꿔 Antigravity로 옮기면 종료 코드 `2`를 훅이 고장 난 것으로 보고 발송을 그대로 실행해요.

| 환경 | 호출을 막는 방법 | 놓치기 쉬운 점 | MCP 도구 이름 |
| --- | --- | --- | --- |
| Claude Code | 종료 코드 `2`, 사유는 표준 오류(stderr)로 출력 | 다른 번호로 끝나면 막히지 않아요 | `mcp__서버__도구` |
| Codex | 종료 코드 `2`, 사유는 표준 오류(stderr)로 출력 | 새로 넣거나 고친 훅은 사용자가 검토하고 신뢰한다고 표시할 때까지 돌지 않아요 | `mcp__서버__도구` |
| Google Antigravity | 종료 코드 `0`으로 끝내고 `{"decision": "deny", "reason": "사유"}`를 표준 출력으로 출력 | 종료 코드가 `0`이 아니면 실행 실패로 보고 도구를 그대로 실행해요 | 기본은 `call_mcp_tool`, 미리 불러오게 설정한 서버는 `mcp_서버_도구` |

설정 파일의 자리도 달라요. Claude Code는 `.claude/settings.json`, Codex는 `.codex/hooks.json`, Antigravity는 `.agents/hooks.json`이에요. 표의 내용은 2026년 12월 22일에 공식 문서로 확인했고, Codex와 Antigravity에서 직접 돌려 보지는 않았어요. 옮긴 뒤에는 막혀야 할 도구를 연습 환경에서 한 번 불러 정말 막히는지 확인해요.

## 공식 문서

- [Claude Code 훅의 실행 시점과 종료 코드](https://code.claude.com/docs/en/hooks)
- [Codex의 도구 호출 훅](https://learn.chatgpt.com/docs/hooks)
- [Google Antigravity의 훅 설정](https://antigravity.google/docs/hooks/)
- [OWASP의 에이전트 권한 제한 지침](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)

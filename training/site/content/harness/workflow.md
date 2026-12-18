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

## 승인 범위를 코드로 확인해요

승인 기록은 담당자가 승인한 시점의 값을 별도로 저장해요. 아래 코드는 가상의 기록 두 개를 비교해요. 네트워크를 사용하지 않아요.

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
draft.update(revision=2, text="반품을 접수했어요.")
print(check(draft, approved, set()))
```

순서대로 `발송 조건 충족`, `이미 발송`, `승인 필요`가 나와요. 마지막 문장은 실제로 접수했는지 확인할 수 없으니 반려해야 해요. `approved = draft.copy()`를 `approved = draft`로 바꾸면 두 변수가 같은 딕셔너리를 가리켜요. 이때 마지막 결과가 왜 달라지는지 확인해 보세요.

실습은 문의마다 첫 안내 한 번만 다뤄요. 운영할 때는 발송 요청마다 고유 번호를 만들고 재시도 때도 같은 번호를 써요. 동시에 두 요청이 와도 한 건만 처리하도록 저장소에서 중복 등록을 막아요. 발송 도중 응답이 끊겼다면 먼저 전송 이력을 확인해요.

## 도구가 실행되기 전에 훅을 걸어요

> 확인일: 2026-12-18 · 훅 이름(`PreToolUse`), 설정 파일 경로(`.claude/settings.json`)와 도구 이름 형식은 이 날짜 기준이에요. 도구 버전에 따라 달라질 수 있으니 옮겨 쓰기 전에 아래 공식 문서를 다시 확인해요.

훅은 특정 사건이 일어날 때 실행하는 코드예요. 초안 작성 단계에서 발송 도구를 호출하려는 순간에 멈추려면 호출 전 훅인 `PreToolUse`를 써요. 호출 후에 검사하면 이미 고객이 메시지를 받았을 수 있어요.

다음은 Claude Code의 프로젝트 설정 파일 `.claude/settings.json`에 넣는 예시예요. 가상의 MCP 서버 `training`이 제공하는 `send_reply` 도구만 골라요. macOS나 Linux의 셸에서 실행하는 명령은 거부 사유를 출력하고 종료해요. 서버를 설치하거나 연결할 필요는 없어요.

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

이 훅의 종료 코드 `2`는 해당 호출을 막아요. `mcp__training__read_policy`는 이름이 달라 이 규칙에 걸리지 않아요. 다른 이름으로 발송할 수 있는 도구도 그냥 지나쳐요. 그래서 발송 권한은 초안 작성 계정에서 빼고 승인된 건을 처리하는 별도 서비스에만 줘요.

Codex와 Google Antigravity에서도 `PreToolUse`를 지원해요. 도구 이름과 설정 형식은 환경마다 달라요. 옮겨 쓸 때는 각 환경에서 실제로 기록한 도구 이름을 먼저 확인해요.

## 공식 문서

- [Claude Code 훅의 실행 시점과 종료 코드](https://code.claude.com/docs/en/hooks)
- [Codex의 도구 호출 훅](https://developers.openai.com/codex/hooks/)
- [Google Antigravity의 훅 설정](https://antigravity.google/docs/hooks/)
- [OWASP의 에이전트 권한 제한 지침](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)

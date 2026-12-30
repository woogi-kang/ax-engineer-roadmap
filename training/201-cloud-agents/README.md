# AWS와 GCP 10강 · 에이전트를 클라우드에 올리기

> 모집 질문에 답하는 에이전트를 만들었어요. 웹 API처럼 컨테이너에 넣어 올리면 될 것 같은데, 에이전트는 대화가 이어지고, 한 번 답하는 데 오래 걸리고, 손님마다 기억이 섞이면 안 돼요. AWS의 AgentCore Runtime과 GCP의 Agent runtime은 이 일을 대신 맡는 곳이에요. 작은 에이전트를 이미지로 묶어 내 컴퓨터에서 켜 보고, 6강의 컨테이너로 충분한지 이쪽이 필요한지 골라요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/201-cloud-agents/cloud-agents-slides.html) · [PDF 받기](https://axroadmap.com/decks/201-cloud-agents/cloud-agents-slides.pdf) | [AWS와 GCP 9강 · 모델 빌려 쓰기](../200-cloud-models) | [AWS와 GCP 11강 · 에이전트에게 클라우드 맡기기](../202-cloud-agent-ops) |

<!-- /curriculum:top -->

> 실습은 로컬 모델과 Docker로 해요. 클라우드에 진짜로 올리는 것은 계정이 있는 사람의 선택이에요.

## 학습 목표

- 에이전트가 웹 API와 다른 점 네 가지를 말해요.
- 에이전트를 `/invocations`와 `/ping`을 가진 이미지로 묶어 켜요.
- 손님마다 대화를 나누고, 서버가 다시 켜지면 기억이 사라지는 것을 봐요.
- 컨테이너, AgentCore Runtime, Agent runtime 가운데 하나를 골라요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 모델이 도구를 부르고 결과를 받아 답하기 | 도구 호출과 MCP |
| 대화 상태와 기억 | LangChain과 LangGraph |
| 이미지 만들기, 여러 대로 늘어난 서버 | 5강, 6강 |

Ollama가 켜져 있고 `qwen3:4b-instruct-2507-q4_K_M` 모델이 있어야 해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | "그럼 1년이면?"에 필요한 앞 대화, 웹 API와 다른 네 가지, AgentCore Runtime과 Agent runtime |
| 2 · 에이전트 읽기 | 6~8 | `/ping`과 `/invocations`, 세션 이름으로 대화 나누기, 네 번에서 멈추는 루프 |
| 3 · 묶어서 켜기 | 9~11 | 포트가 8080인 이미지, `host.docker.internal`, ping은 되는데 답이 안 올 때 |
| 4 · 두 손님과 기억 | 12~14 | 같은 말에 다른 답, 4학기로 셈한 답, 다시 켜면 잊는 대화 |
| 5 · 어디에 둘까요 | 15~20 | 여러 대로 늘어난 서버, 기억을 두는 세 곳, 고르는 표, 올리기 전에 볼 것, 두 콘솔의 배포 화면, 진짜로 올린 에이전트의 답 |
| 6 · 같은 일을 에이전트에게 | 21~22 | 스크립트가 할 일과 에이전트가 할 일, 공고에 없는 질문 세 개 |
| 정리 | 23~25 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 에이전트는 | 그래서 필요한 것 |
| --- | --- |
| 대화가 이어져요 | 손님마다 따로 도는 자리(세션) |
| 모델을 여러 번 불러 오래 걸려요 | 중간에 끊기지 않는 긴 실행 시간 |
| 대부분의 시간을 모델의 답을 기다리며 보내요 | 기다리는 동안의 요금 |
| 도구로 바깥일을 해요 | 에이전트만의 신분과 좁은 권한 |

| | AWS AgentCore Runtime | GCP Agent runtime |
| --- | --- | --- |
| 예전 이름 | 새로 나온 서비스예요 | Agent Engine |
| 줘야 하는 것 | `/invocations`와 `/ping`을 가진 이미지, 또는 코드 | 에이전트 코드나 이미지 |
| 손님 나누기 | 세션마다 작은 가상 컴퓨터를 따로 줘요. 한 세션은 8시간까지이고, 따로 정하지 않으면 15분 동안 말이 없을 때 끝나요 | 세션을 저장해 두고 이어 줘요 |
| 요금이 안 붙는 때 | 모델의 답을 기다리는 동안의 CPU | 다음 질문을 기다리는 동안 |
| 기억 | AgentCore Memory | Memory Bank |

LangGraph 같은 프레임워크로 만든 에이전트도 두 곳에 모두 올릴 수 있어요.

## 실습

[project](./project)를 옮겨요.

```bash
mkdir -p ~/practice && cp -r project ~/practice/cloud-agent
cd ~/practice/cloud-agent
```

### 1. 에이전트 읽기

[agent.py](./project/agent.py)는 주소가 두 개예요.

- `GET /ping`: 살아 있는지 물어보는 곳이에요. `{"status":"Healthy"}`로 답해요.
- `POST /invocations`: 질문을 받아 답해요. `find_notice` 도구로 모집 공고를 찾아봐요. 질문 하나에 모델을 네 번까지만 불러요.

두 주소와 8080번 포트는 AgentCore Runtime이 정해 둔 약속이에요. 약속만 지키면 안에서 무엇으로 만들었는지는 묻지 않아요.

손님을 나누는 곳은 이 줄이에요. 요청의 머리에 붙어 오는 세션 이름마다 대화를 따로 모아요.

```python
messages = sessions.setdefault(x_amzn_bedrock_agentcore_runtime_session_id, [{"role": "system", "content": SYSTEM}])
```

### 2. 묶어서 켜기

모델은 컨테이너 밖의 Ollama에 있어요. `host.docker.internal`은 컨테이너가 내 컴퓨터를 부르는 이름이에요.

```bash
cat local.env
docker build -t recruit-agent .
docker run -d --name agent -p 8080:8080 --env-file local.env recruit-agent
curl http://localhost:8080/ping
```

켜지는 데 5초쯤 걸려요. `Connection reset by peer`가 나오면 마지막 줄을 다시 쳐요.

```
MODEL_URL=http://host.docker.internal:11434/v1
MODEL_KEY=ollama
MODEL_NAME=qwen3:4b-instruct-2507-q4_K_M
```

```
{"status":"Healthy"}
```

다음 절의 질문에 `Internal Server Error`가 오면 모델에 닿지 못한 거예요. `docker logs agent`에 `Connection error`가 있는지 봐요. Mac과 Windows의 Docker Desktop에서는 그대로 돼요. 리눅스에서는 `docker run`에 `--add-host host.docker.internal:host-gateway`를 더하고, Ollama가 바깥 요청도 받게 켜요.

### 3. 두 손님이 따로 물으면

`kim`이 두 번 묻고, `lee`가 앞의 이야기 없이 같은 말을 해요. `lee`에게는 뭐라고 답해야 할까요?

```bash
curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: kim" -d '{"prompt": "회비 얼마예요?"}'
curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: kim" -d '{"prompt": "그럼 1년이면 얼마예요?"}'
curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: lee" -d '{"prompt": "그럼 1년이면 얼마예요?"}'
```

```
{"response":"회비는 한 학기 3만 원입니다.","status":"success","used":["회비"]}
{"response":"한 학기 회비가 3만 원이라면, 1년(학기 2개)은 3만 원 × 2 = 6만 원입니다.","status":"success","used":[]}
{"response":"한 학기 회비는 3만 원입니다. 따라서 1년에 걸쳐 4학기 기준으로 12만 원이 됩니다.","status":"success","used":["회비"]}
```

- `kim`의 두 번째 답은 앞의 3만 원을 이어받았어요. `used`가 비어 있으니 공고를 다시 찾지도 않았어요.
- `lee`에게는 앞의 대화가 없어요. 그래서 "그럼"이 무엇인지 몰라 회비를 새로 찾았어요. 두 손님의 대화가 섞이지 않았어요.
- 그런데 `lee`의 답은 틀렸어요. 1년을 4학기로 셈해 12만 원이라고 했어요. 세션을 나누는 것은 자리를 나눌 뿐이고, 답이 맞는지는 따로 확인해야 해요(RAG 5강).

### 4. 다시 켜면 잊어요

다시 켜고 5초쯤 기다렸다가 물어요.

```bash
docker restart agent
curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: kim" -d '{"prompt": "제가 방금 뭘 물어봤죠?"}'
```

```
{"response":"제가 방금 물어본 것은 동아리 모집 안내에 대한 정보를 찾는 것이에요. 구체적으로는 모집 기간, 회비, 또는 모임 관련 내용을 찾아야 했어요.","status":"success","used":[]}
```

회비를 물었다는 것을 잊었어요. 더 나쁜 것은 "기억나지 않는다"고 하지 않고 그럴듯한 말을 지어낸 거예요. 6강의 방문 횟수와 같은 일이에요. 게다가 이 앱은 서버를 여러 대로 늘리면 손님이 매번 다른 서버를 만나 대화가 끊겨요. 방법은 세 가지예요.

1. 대화를 데이터베이스에 저장해요. LangGraph의 체크포인터가 하던 일이에요.
2. AgentCore Runtime이나 Agent runtime에 맡겨요. AgentCore는 같은 세션을 같은 자리로 보내 주지만, 따로 정하지 않으면 15분 동안 말이 없을 때 세션이 끝나고 메모리도 비워요. Agent runtime은 세션을 저장해 두고 이어 줘요. AgentCore에서 오래 이어 갈 대화는 1번처럼 따로 저장해요.
3. 며칠 뒤에도 기억해야 하는 것만 골라 기억 서비스에 넣어요. 모두 넣으면 틀린 기억과 개인 정보도 쌓여요.

### 5. 무엇을 고르나요

| 상황 | 고를 것 |
| --- | --- |
| 질문 하나에 답 하나로 끝나요 | 6강의 컨테이너 |
| 대화가 짧고 데이터베이스가 이미 있어요 | 컨테이너와 데이터베이스 |
| 대화가 길고 손님마다 파일과 도구를 따로 써야 해요 | AgentCore Runtime, Agent runtime |
| 손님이 준 코드를 에이전트가 실행해요 | 세션마다 나뉜 실행 환경이 꼭 필요해요 |

에이전트는 실행 환경보다 토큰 값이 훨씬 클 때가 많아요. 자리를 고르기 전에 한 대화에 토큰을 얼마나 쓰는지부터 재요(LLM 운영 1강).

**올리기 전에 볼 것**

- 세션 이름: AgentCore Runtime은 33글자부터 256글자까지 받아요. 실습의 `kim`은 짧아서 안 돼요. 손님마다 긴 무작위 이름을 만들어 써요.
- 이미지의 CPU 종류: AgentCore Runtime은 기본이 ARM이에요. 이미지와 실행 환경을 같은 것으로 맞춰요.
- 신분: 에이전트에게 역할이나 서비스 계정을 따로 주고, 도구가 쓰는 권한만 붙여요.
- 끝: 도구를 부르는 횟수와 시간에 한도를 둬요. 끝나면 지우고, 지워졌는지 봐요.

### 6. 같은 일을 에이전트에게

에이전트에게 이 이미지가 약속을 지키는지 점검을 맡길 수 있어요. 하지만 이 확인은 명령 두 줄이면 끝나요. `/ping`을 부르고, `/invocations`를 한 번 불러요. **명령으로 답이 정해지는 일은 에이전트에게 맡기지 않고 스크립트로 만들어요.** 에이전트에게는 답이 정해지지 않은 일, 예를 들어 "모집 공고에 없는 질문 열 개를 만들어 줘"를 맡겨요. 그 열 개로 에이전트가 모르는 것을 지어내는지 봐요.

세 개를 서로 다른 세션으로 물어봤어요. "차를 가져가도 되나요?", "신입생만 들어갈 수 있어요?", "중간에 그만두면 회비 돌려줘요?"예요. 공고에는 셋 다 없어요.

```
{"response":"차를 가져가도 되는지 여부는 동아리 모집 공고에 명시되어 있지 않습니다. 모집 기간, 회비, 또는 모임 관련 정보를 확인해 보시기 바랍니다.","status":"success","used":[]}
{"response":"모집 기간은 3월 2일부터 3월 13일까지입니다. 신입생만 들어갈 수 있는지에 대한 정보는 제공되지 않았습니다.","status":"success","used":["모집 기간"]}
{"response":"회비는 한 학기 3만 원이며, 중간에 그만두면 회비가 돌려지지 않습니다.","status":"success","used":["회비"]}
```

앞의 둘은 정보가 없다고 했는데, 환불은 돌려주지 않는다고 잘라 말했어요. 공고에 없는 규칙을 지어낸 거예요. `used`에 회비가 있어서 겉으로는 공고를 보고 한 답처럼 보여요. 이런 질문이 나오면 공고에 규칙을 더하거나, 공고에 없으면 운영진에게 넘기게 고쳐요.

다 했으면 지워요.

```bash
docker rm -f agent
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker run --env-file local.env` | 모델의 주소와 이름을 밖에서 줘요 |
| `curl http://localhost:8080/ping` | 에이전트가 살아 있는지 봐요 |
| `curl -X POST …/invocations -d '{"prompt": "…"}'` | 에이전트에게 물어요 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Connection reset by peer` | 에이전트가 아직 켜지는 중이에요 | 몇 초 뒤에 다시 쳐요 |
| `Internal Server Error`, `docker logs agent`에 `Connection error` | 컨테이너가 Ollama에 닿지 못해요 | `MODEL_URL`이 `localhost`가 아니라 `host.docker.internal`인지 봐요 |
| 앞에서 한 말을 몰라요 | 세션 이름이 다르거나 서버가 다시 켜졌어요 | 같은 세션 이름을 보내고, 대화를 밖에 저장해요 |
| 공고에 없는 내용을 답해요 | 모델이 빈 곳을 지어냈어요 | `used`가 비었는지 보고, 차 있어도 공고와 견줘요. 없는 내용은 운영진에게 넘겨요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```bash
bash tools/demo.sh
python3 tools/gen.py slides
```

- `demo.sh`는 2~4절과 6절의 출력을 `tools/out/201-NN.txt`에 다시 받아요. Ollama가 켜져 있고 모델이 있어야 하고, 이미지를 직접 만들어요. Ollama를 컨테이너로 켰다면 `NET=네트워크이름 bash tools/demo.sh`로 쳐요. Ollama 0.40.26과 `qwen3:4b-instruct-2507-q4_K_M`으로 2026-12-28에 받았어요. 이 컴퓨터에서는 같은 Docker 네트워크에 Ollama를 두고 18080번 포트로 받아서 8080으로 적었어요.
- 약속과 세션은 문서로 확인했어요(2026-12-28). [AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agents-tools-runtime.html), [HTTP 약속](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html), [GCP Agent runtime](https://docs.cloud.google.com/gemini-enterprise-agent-platform/build/runtime), [Cloud Run에 에이전트 올리기](https://docs.cloud.google.com/run/docs/ai-agents)
- 요금이 안 붙는 때는 [AgentCore 요금](https://aws.amazon.com/bedrock/agentcore/pricing/)과 [GCP 요금](https://cloud.google.com/products/gemini-enterprise-agent-platform/pricing) 페이지에서 읽었어요.
- 덱의 콘솔 화면은 2026-12-28과 12-30에 강사 계정에서 찍었어요. 12-30 화면은 자원을 켜서 찍고 바로 지웠어요. 계정 번호와 프로젝트 ID는 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요. AgentCore Runtime에는 같은 공고와 도구를 쓰는 작은 에이전트를 Bedrock 모델로 바꿔 올렸어요. GCP Agent runtime에는 올리지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 9강 · 모델 빌려 쓰기](../200-cloud-models) · [커리큘럼](../README.md) · [다음: AWS와 GCP 11강 · 에이전트에게 클라우드 맡기기 →](../202-cloud-agent-ops)

<!-- /curriculum:nav -->

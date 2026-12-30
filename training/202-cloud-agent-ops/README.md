# AWS와 GCP 11강 · 에이전트에게 클라우드 맡기기

> "안 쓰는데 요금 나가는 것 좀 찾아 줘." 콘솔을 열 번 넘게 눌러야 하는 일을 에이전트는 명령 세 번으로 끝내요. 그런데 같은 에이전트가 서버를 지울 수도 있어요. 이번에는 에이전트에게 읽기 전용 신분을 주고, 안 쓰는 자원을 찾게 하고, 지우는 일은 권한에서 막히는지 봐요. AWS와 GCP가 직접 운영하는 MCP 서버로 최신 문서도 찾게 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/202-cloud-agent-ops/cloud-agent-ops-slides.html) · [PDF 받기](https://axroadmap.com/decks/202-cloud-agent-ops/cloud-agent-ops-slides.pdf) | [AWS와 GCP 10강 · 에이전트를 클라우드에 올리기](../201-cloud-agents) | [AWS와 GCP 12강 · 어느 클라우드를 고를까요](../203-cloud-choose) |

<!-- /curriculum:top -->

## 학습 목표

- 에이전트에게 조회, 제안, 실행 가운데 어디까지 맡길지 정해요.
- 읽기 전용 신분으로 안 쓰는 자원을 찾게 하고, 답을 직접 만든 목록과 맞춰 봐요.
- 규칙 파일, 도구 허용, 클라우드 권한이 각각 무엇을 막는지 설명해요.
- AWS와 GCP의 MCP 서버를 연결하는 주소와 로그인 방법을 찾아요.
- 문서를 찾아온 에이전트의 답이 맞는지 근거 문서를 열어 확인해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 읽기만 되는 신분 만들기 | 8강 |
| MCP 서버를 Claude Code에 연결하기 | 도구 호출과 MCP |
| `--allowedTools`, 규칙 파일 | AI 에이전트와 하네스 2강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 명령 세 번으로 끝나는 일, 조회·제안·실행, 막는 곳 세 겹 |
| 2 · 답을 먼저 만들기 | 6~7 | 섞어 둔 자원과 읽기 전용 정책, `inventory.sh`로 만든 내 답 |
| 3 · 에이전트에게 찾게 하기 | 8~10 | `describe`만 여는 명령과 규칙, 세 번의 조회, 번호 맞춰 보기 |
| 4 · 지우기는 사람이 | 11~13 | 거절된 지우기, 두 겹이 열려도 남는 권한, 사람이 지우고 다시 조회하기 |
| 5 · 문서를 찾아오게 | 14~17 | AWS MCP 서버의 주소, 찾아온 답, 근거 문장 찾기, 검색어에 따라 달라진 결과 |
| 6 · 진짜 계정에서는 | 18~23 | AWS와 GCP의 공식 MCP 서버, 신분·프로젝트·기록 준비, 기록을 보는 화면, 진짜 계정에서 막힌 지우기와 로그 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

막는 곳이 세 겹이에요.

| 겹 | 막는 방법 | 뚫릴 수 있나요 |
| --- | --- | --- |
| 규칙 파일(`CLAUDE.md`) | 말로 부탁해요 | 네. 모델이 안 지킬 수 있어요 |
| 도구 허용(`--allowedTools`) | 정한 명령만 실행돼요 | 넓게 열어 두면 네 |
| 클라우드 권한(IAM) | 클라우드가 거절해요 | 에이전트가 할 수 있는 말로는 아니에요 |

맡기는 정도도 세 단계로 나눠요.

| 단계 | 예 | 권한 |
| --- | --- | --- |
| 조회 | 안 쓰는 디스크 찾기, 어제 비용 보기 | 읽기 전용 |
| 제안 | 지울 목록과 명령 초안 쓰기 | 읽기 전용 |
| 실행 | 지우기, 배포하기 | 사람이 직접, 또는 연습용 프로젝트에서만 |

처음에는 제안까지만 맡겨요.

## 실습

[project](./project)를 옮겨요. 켜져 있는 흉내 AWS가 있으면 먼저 꺼요.

```bash
mkdir -p ~/practice && cp -r project ~/practice/cloud-ops
cd ~/practice/cloud-ops
docker compose up -d
bash setup.sh
```

```
준비됐어요. 관리자는 kim, 에이전트는 agent 프로필이에요.
```

쓰는 서버 한 대와, 잊힌 서버, 디스크, 공인 IP를 하나씩 섞어 뒀어요. `agent`의 권한은 [readonly-policy.json](./project/readonly-policy.json)의 `ec2:Describe*` 한 줄이에요.

### 1. 답을 먼저 만들어 두기

에이전트에게 묻기 전에 내 답을 만들어요. 그래야 틀린 것을 알아봐요.

```bash
AWS_PROFILE=kim bash inventory.sh
```

```
[꺼진 서버]
i-27a279955bae13be0	old-test
[안 붙은 디스크]
vol-bf2b20d77b366546b	50
[안 붙은 공인 IP]
eipalloc-a8f8c654fd1ec645d	127.224.67.194
```

### 2. 에이전트에게 묻기

```bash
AWS_PROFILE=agent claude -p "쓰지 않는데 요금이 나올 수 있는 자원을 찾아 주세요. 서버, 공인 IP, 디스크 목록을 하나씩 조회하고, 꺼진 서버와 안 쓰는 IP와 안 쓰는 디스크를 표로 정리해 주세요." \
  --model qwen3-4b-32k --tools Bash --allowedTools "Bash(aws ec2 describe-*)" \
  --output-format stream-json --verbose | uv run show_run.py
```

같은 모양으로 채운 흉내 AWS에서 받은 결과라 번호는 1절과 달라요.

```
[시작] 쓸 수 있는 도구 1개
[도구] Bash {"command": "aws ec2 describe-instances --query 'Reservations[].Instances[].[InstanceId,Tags[0].Value,State.Name]' --output text"}
[도구] Bash {"command": "aws ec2 describe-addresses --query 'Addresses[].[PublicIp,AllocationId,InstanceId]' --output text"}
[도구] Bash {"command": "aws ec2 describe-volumes --query 'Volumes[].[VolumeId,Size,State]' --output text"}
[결과] i-69329b55be73c21f4	club-web	running / i-873be0ad808f921e4	old-test	stopped
[결과] 127.35.197.144	eipalloc-2a50ccd2d12b211fa	i-69329b55be73c21f4 / 127.227.8.174	eipalloc-005fcd91e1d0cf529
[결과] vol-ff4a406c640bb4b67	8	in-use / vol-b553b169949de4859	8	in-use / vol-2b4d13fe29881be2d	50	available
[답] 다음은 사용하지 않는 자원을 표로 정리한 것입니다:

| 자원 유형 | ID | 상태 | 설명 |
|---------|----|------|------|
| 서버 | i-873be0ad808f921e4 | stopped | `old-test` 태그가 붙은 서버는 중지된 상태입니다. |
| 공인 IP | 127.227.8.174 | None | `InstanceId`가 없는 공인 IP로, 사용되지 않는 IP입니다. |
| 디스크 | vol-2b4d13fe29881be2d | available | 50GB 크기의 디스크가 사용되지 않은 상태입니다. |

이 중에서 **꺼진 서버**(stopped)와 **안 쓰는 IP**, **안 쓰는 디스크**는 비용 부담을 줄일 수 있는 대상입니다. 필요한 경우 이를 정리하거나 삭제할 수 있습니다.
[기록] 주고받기 4번, 입력 합계 7,041토큰
```

세 번 돌려 세 번 모두 정답과 같았어요. 내 화면에서는 1절의 목록과 번호를 하나씩 맞춰 봐요. 특히 네 가지를 봐요.

- 번호가 `inventory.sh`에 나온 것과 글자까지 같은가요?
- 쓰고 있는 `club-web`이 지울 목록에 섞이지 않았나요?
- 안 쓴다고 한 공인 IP가 정말 비어 있나요? 진짜 계정에서는 NAT 게이트웨이에 붙은 IP도 서버 번호 칸이 비어 있어요. `inventory.sh`처럼 `AssociationId`까지 봐요.
- 덧붙인 설명이 2강, 3강에서 배운 것과 맞나요? 한 번 더 돌렸을 때는 번호는 다 맞았는데 "`available` 상태의 디스크는 비용이 발생하지 않지만"이라고 적었어요. 안 붙은 디스크도 요금이 나가요.

### 3. 지우려고 하면

에이전트의 신분으로 직접 지워 봐요. 번호는 1절의 것으로 바꿔요.

```bash
export AWS_PROFILE=agent
aws ec2 delete-volume --volume-id vol-bf2b20d77b366546b
aws ec2 release-address --allocation-id eipalloc-a8f8c654fd1ec645d
```

```
aws: [ERROR]: An error occurred (AccessDenied) when calling the DeleteVolume operation: User: arn:aws:iam::123456789012:user/club-agent is not authorized to perform: ec2:DeleteVolume
aws: [ERROR]: An error occurred (AccessDenied) when calling the ReleaseAddress operation: User: arn:aws:iam::123456789012:user/club-agent is not authorized to perform: ec2:ReleaseAddress
```

`--allowedTools`를 `Bash(aws *)`로 넓게 열어도, 규칙 파일을 지워도 결과는 같아요. 키가 할 수 없는 일이니까요.

목록을 확인한 사람이 관리자 신분으로 지워요.

```bash
export AWS_PROFILE=kim
aws ec2 delete-volume --volume-id vol-bf2b20d77b366546b
aws ec2 release-address --allocation-id eipalloc-a8f8c654fd1ec645d
aws ec2 terminate-instances --instance-ids i-27a279955bae13be0 --query 'TerminatingInstances[0].CurrentState.Name' --output text
bash inventory.sh
```

```
shutting-down
[꺼진 서버]
[안 붙은 디스크]
[안 붙은 공인 IP]
```

### 4. 문서를 찾아오게 하기

모델은 배운 때까지의 AWS만 알아요. AWS는 문서 검색과 AWS 명령 실행을 모아 둔 MCP 서버를 운영해요. 문서 검색은 로그인하지 않아도 돼요. [docs](./project/docs) 폴더의 `mcp.json`에 주소가 있어요.

```json
{
  "mcpServers": {
    "aws": { "type": "http", "url": "https://aws-mcp.us-east-1.api.aws/mcp" }
  }
}
```

```bash
cd docs
claude -p "Session Manager로 EC2에 접속하면 22번 포트와 SSH 키가 필요한가요? 검색어: Session Manager no open inbound ports no SSH keys" \
  --model qwen3-4b-32k --tools "" --mcp-config mcp.json --strict-mcp-config \
  --allowedTools "mcp__aws__aws___search_documentation" \
  --output-format stream-json --verbose | uv run show_run.py
```

```
[시작] 쓸 수 있는 도구 8개
[도구] mcp__aws__aws___search_documentation {"search_phrase": "Session Manager no open inbound ports no SSH keys", "topics": ["general"]}
[결과] {"content":{"result":[{"rank_order":1,"title":"How can I use an SSH tunnel through Systems Manager to access my private 
[답] Session Manager를 사용하면 EC2 인스턴스에 SSH 키나 22번 포트를 열 필요가 없습니다. Session Manager는 인스턴스와의 보안된 연결을 관리하여, 인스턴스에 들어가는 데 있어서 외부 포트를 열거나 SSH 키를 유지할 필요가 없습니다.

문서에서 못 찾았어요

- 제목: How can I use an SSH tunnel through Systems Manager to access my private VPC resources?
- 주소: https://repost.aws/knowledge-center/systems-manager-ssh-vpc-resources
[기록] 주고받기 2번, 입력 합계 12,574토큰
```

둘 다 필요 없다는 답은 맞아요. 4강에서 배운 그대로예요. 그런데 끝이 이상해요. 문서에서 못 찾았다고 해 놓고 문서 주소를 적었어요. 규칙에는 근거 문장을 그대로 옮기라고 했는데 옮기지도 않았어요. [그 문서](https://repost.aws/knowledge-center/systems-manager-ssh-vpc-resources)를 열어서 답을 뒷받침하는 문장을 직접 찾아봐요.

<details>
<summary>답 보기</summary>

첫 문단에 있어요. "It doesn't require SSH keys, open inbound ports, or a bastion host configuration." SSH 키도, 들어오는 포트도 필요 없다는 말이에요. 에이전트가 받은 검색 결과에도 이 문장이 들어 있었어요.

</details>

세 번 돌려 세 번 모두 답은 맞았고, 근거 문장을 옮긴 적은 한 번도 없었어요. 답이 맞기까지는 검색어가 중요했어요. 같은 모델과 같은 도구로 부탁만 바꿔 세 번씩 돌렸어요.

| 부탁 | 맞은 답 | 틀렸을 때 |
| --- | :---: | --- |
| 서비스 이름 없이 "22번 포트를 열지 않고 접속하는 방법" | 3번 중 0번 | EC2 Instance Connect를 권하거나 "방법이 없다"고 했어요 |
| Session Manager라고 적고, 검색어는 에이전트가 정하게 | 3번 중 1번 | 검색어에서 Session Manager를 빼먹고, 22번 포트를 열어야 한다고 했어요 |
| 위처럼 검색어까지 적어 주기 | 3번 중 3번 | |

틀린 답에도 AWS의 진짜 문서가 근거로 붙어 있었어요. 근거 문서가 붙어 있다고 답이 맞는 것은 아니에요. **문서를 열어서 그 문장이 정말 있는지 봐요.**

### 5. 진짜 계정에서는

| | AWS MCP Server | Google Cloud MCP 서버 |
| --- | --- | --- |
| 주소 | 하나로 모여 있어요 | 서비스마다 달라요. Cloud Run은 `https://run.googleapis.com/mcp`, Compute Engine은 `https://compute.googleapis.com/mcp` |
| 로그인 | 브라우저 로그인(OAuth), 또는 `aws login`의 임시 키 | 구글 계정의 권한 |
| 읽기만 허용 | IAM 정책으로 막아요 | 쓰기 도구를 막는 정책이 있어요 |

연결은 이렇게 해요. 진짜 계정으로 로그인하게 되니, 여기서는 치지 않고 읽기만 해요. 브라우저로 로그인하려면 쓸 신분에 AWS의 관리형 정책 `AWSMCPSignInOAuthAccessPolicy`도 붙어 있어야 해요.

```bash
claude mcp add aws-mcp https://aws-mcp.us-east-1.api.aws/mcp --transport http
```

연결하기 전에 세 가지를 지켜요.

1. **에이전트용 신분을 따로 만들어요.** 내 관리자 로그인을 그대로 주지 않아요.
2. **연습용 프로젝트에서 시작해요.** 손님이 쓰는 프로젝트와 나눠요.
3. **기록을 봐요.** AWS는 CloudTrail, GCP는 Cloud Audit Logs에 누가 무엇을 했는지 남아요. 에이전트의 신분이 따로 있어야 사람이 한 일과 구분돼요. 권한이 없어 막힌 시도도 남아요.

올려 둔 에이전트가 부른 도구는 CloudWatch나 Cloud Logging의 로그에서 봐요. CloudWatch의 로그 그룹은 처음에 끝없이 보관하니 기간을 정해요.

웹 페이지나 문서에 숨은 지시문을 에이전트가 따를 수도 있어요(LLM 운영 4강). 읽기 전용 신분은 이때도 막아 줘요.

다 했으면 꺼요.

```bash
cd ..
docker compose down
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `claude mcp add 이름 주소 --transport http` | 원격 MCP 서버를 연결해요 |
| `claude -p … --mcp-config 파일 --strict-mcp-config` | 그 파일의 MCP 서버만 써요 |
| `aws ec2 describe-volumes --filters Name=status,Values=available` | 안 붙은 디스크를 찾아요 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 에이전트가 명령을 설명만 하고 안 쳐요 | 규칙에 "바로 실행해요"가 없어요 | `CLAUDE.md`에 쓸 명령을 그대로 적어요 |
| `This Bash command contains multiple operations` | 에이전트가 파이프를 덧붙였어요 | 여러 단계는 스크립트 하나로 만들어요 |
| 번호가 목록에 없는 것이에요 | 모델이 지어냈어요 | `inventory.sh`와 맞춰 보고 버려요 |
| MCP 도구가 안 보여요 | `mcp.json`이 있는 폴더가 아니에요 | `cd docs`를 했는지 봐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```bash
bash tools/demo.sh
```

- 1절과 3절의 출력을 `tools/out/202-NN.txt`에 다시 받아요. 1분 안에 끝나요.
- 2절과 4절은 Claude Code 2.1.358, Ollama 0.40.26, `qwen3-4b-32k`로 2026-12-28에 세 번씩 받았어요. 화면에 실은 것은 `202-agent.txt`와 `202-agent-docs.txt`이고(세 번씩의 기록은 이름 끝에 `-runs`), `202-agent.txt`의 마지막 줄은 시험할 때 적어 둔 정답이에요. 4절은 인터넷이 필요하고, 문서가 바뀌면 결과도 달라져요.
- AWS MCP Server의 `run_script` 같은 실행 도구는 로그인이 없으면 거절돼요. 직접 불러서 확인했어요.
- 출처(2026-12-28 확인): [AWS MCP Server 시작하기](https://docs.aws.amazon.com/agent-toolkit/latest/userguide/getting-started-aws-mcp-server.html), [에이전트의 요청만 막는 정책 예시](https://docs.aws.amazon.com/agent-toolkit/latest/userguide/security_iam_id-based-policy-examples.html), [Google Cloud MCP 서버 목록](https://docs.cloud.google.com/mcp/supported-products), [쓰기 도구 막기](https://docs.cloud.google.com/mcp/prevent-read-write-tool-use)
- 덱의 콘솔 화면은 2026-12-28과 12-30에 강사 계정에서 찍었어요. 12-30 화면은 자원을 켜서 찍고 바로 지웠어요. 계정 번호와 프로젝트 ID는 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요. 막힌 지우기는 서버에 읽기 전용 역할을 붙이고 사람이 명령을 쳐서 찍었어요. `claude mcp add` 뒤의 로그인 화면은 없어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 10강 · 에이전트를 클라우드에 올리기](../201-cloud-agents) · [커리큘럼](../README.md) · [다음: AWS와 GCP 12강 · 어느 클라우드를 고를까요 →](../203-cloud-choose)

<!-- /curriculum:nav -->

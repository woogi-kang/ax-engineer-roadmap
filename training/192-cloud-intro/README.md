# AWS와 GCP 1강 · 클라우드는 무엇을 빌려주나요

> 카페 API가 내 노트북에서만 돌면, 노트북을 덮는 순간 손님은 주문을 못 해요. 클라우드는 꺼지지 않는 컴퓨터와 그 위의 기능을 시간 단위로 빌려주는 곳이에요. AWS와 GCP는 같은 기능에 다른 이름을 붙여요. 이 강의에서는 이름을 외우는 대신 "무슨 일을 맡기나"로 나눠서, 처음 보는 서비스 이름도 자리를 찾게 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/192-cloud-intro/cloud-intro-slides.html) · [PDF 받기](https://axroadmap.com/decks/192-cloud-intro/cloud-intro-slides.pdf) | [AI 에이전트 실무 4강 · 작은 시연으로 확인받고 넘기기](../213-demo-handoff) | [AWS와 GCP 2강 · 계정과 요금 사고 막기](../193-cloud-billing) |

<!-- /curriculum:top -->

## 학습 목표

- 내 컴퓨터, 서버 한 대, 클라우드의 차이를 한 문장씩 말해요.
- 맡기는 일 아홉 가지에 AWS 이름과 GCP 이름을 붙여요.
- 리전과 영역이 무엇이고, 왜 서울을 고르는지 설명해요.
- 어디까지 클라우드가 책임지고 어디부터 내 책임인지 나눠요.
- 이름이 바뀐 서비스를 만났을 때 확인할 곳을 알아요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| Vercel에 화면 올리기 | Next.js 10강 |
| Supabase에 데이터베이스 맡기기 | Supabase 1강 |

두 강의에서 이미 클라우드를 써 봤어요. Vercel은 화면을, Supabase는 데이터베이스를 맡아 줬어요. 두 회사도 다른 클라우드의 컴퓨터를 빌려 그 위에 서비스를 만들어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 이름만 다르고 같은 일, 컴퓨터를 빌리는 까닭, 이미 써 본 Vercel과 Supabase |
| 2 · 무슨 일을 맡기나요 | 6~10 | 맡기는 일 아홉 가지의 짝, 말은 같은데 뜻이 다른 네 가지, 방화벽을 두는 곳, 콘솔에서 프로젝트 고르기 |
| 3 · 리전과 영역 | 11~14 | 서울 리전의 이름과 영역, 리전을 고르는 세 가지, 만든 서버가 안 보일 때, 콘솔에서 리전 고르기 |
| 4 · 어디까지 맡기나요 | 15~16 | 클라우드가 할 일과 내가 할 일, 언제나 내 몫인 데이터와 권한 |
| 5 · 이름표 붙이기 | 17~20 | 동아리 신청 서비스의 이름표, IAM의 일이 아닌 것, 바뀐 이름, 처음 보는 이름 확인하기 |
| 정리 | 21~23 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

### 무슨 일을 맡기나요

| 맡기는 일 | AWS | GCP | 배우는 강의 |
| --- | --- | --- | :---: |
| 컴퓨터 한 대 | EC2 | Compute Engine | 3 |
| 컨테이너만 주면 켜 주기 | ECS Express Mode | Cloud Run | 6 |
| 함수 하나만 실행 | Lambda | Cloud Run functions | 6 |
| 파일 보관 | S3 | Cloud Storage | 7 |
| PostgreSQL 관리 | RDS, Aurora | Cloud SQL, AlloyDB | 7 |
| 누가 무엇을 할 수 있나 | IAM | IAM | 8 |
| 비밀 값 | Secrets Manager | Secret Manager | 8 |
| 모델 빌려 쓰기 | Bedrock | Gemini platform | 9 |
| 에이전트 실행 | Bedrock AgentCore | Agent runtime | 10 |

Azure도 같은 일을 해요. 컴퓨터는 Virtual Machines, 컨테이너는 Container Apps, 파일은 Blob Storage예요. 이 과목에서는 이름만 봐요.

이름이 비슷하다고 똑같지는 않아요. 다르게 움직이는 곳은 강의마다 따로 적어요. 가장 많이 헷갈리는 네 가지만 먼저 봐요.

| 말 | AWS에서 | GCP에서 |
| --- | --- | --- |
| 역할(role) | 권한이 붙은 신분을 잠깐 빌려 써요 | 권한 묶음을 사람이나 앱에 붙여요 |
| 프로젝트 | 새 시작 화면에서 계정 하나를 담는 단위예요 | 모든 자원이 들어가는 기본 단위예요 |
| VPC(사설 네트워크) | 리전 하나 안에 있어요 | 전 세계에 걸쳐 있어요 |
| 방화벽 | 서버에 붙여요 | 네트워크에 만들어요 |

### 리전과 영역

- **리전**은 데이터센터가 모인 지역이에요. 서울은 AWS에서 `ap-northeast-2`, GCP에서 `asia-northeast3`이에요.
- **영역**은 리전 안에서 전기와 네트워크가 나뉜 데이터센터 묶음이에요. `ap-northeast-2a`, `asia-northeast3-a`처럼 끝에 글자가 붙어요. AWS는 가용 영역이라고 불러요.

리전을 고를 때는 손님과 가까운지, 쓰려는 기능이 그 리전에 있는지, 데이터를 한국 안에 둬야 하는지를 봐요. 손님이 한국에 있으면 서울부터 골라요. AWS는 새 시작 화면으로 가입하면 리전을 고르는 곳이 없고, 주소가 한국이면 시드니(`ap-southeast-2`)로 정해져요. 서울을 쓰려면 고급(advanced) 가입을 해요. 지출 한도와 이어지는 이야기라 2강에서 다시 봐요. 새 모델이나 무료 등급은 서울에 없을 때가 있어요. GCP의 무료 가상 컴퓨터는 미국 리전에서만 돼요.

### 어디까지 맡기나요

위로 갈수록 내가 할 일이 많고, 아래로 갈수록 클라우드가 많이 해 줘요.

| 맡기는 방법 | 내가 할 일 | 클라우드가 할 일 |
| --- | --- | --- |
| 가상 컴퓨터(EC2, Compute Engine) | 운영체제 업데이트, 앱, 데이터, 권한 | 건물, 전기, 기계 |
| 컨테이너(ECS, Cloud Run) | 이미지, 데이터, 권한 | 운영체제와 켜고 끄기까지 |
| 함수(Lambda) | 코드, 데이터, 권한 | 실행 환경까지 |
| 완성된 서비스(Vercel, Supabase) | 설정, 데이터, 권한 | 거의 모두 |

**데이터와 권한은 어느 칸에서나 내 몫이에요.** 버킷을 공개로 열었거나 비밀번호를 GitHub에 올려서 난 사고는 클라우드가 책임져 주지 않아요.

## 실습

종이나 메모장만 있으면 돼요.

### 1. 이름표 붙이기

동아리 모집 신청 서비스가 하는 일이에요. 위의 표를 가리고 AWS 이름과 GCP 이름을 적어 봐요.

| 하는 일 | AWS | GCP |
| --- | --- | --- |
| 신청 화면과 API를 컨테이너로 켜요 | | |
| 포스터 사진을 보관해요 | | |
| 신청자 명단을 PostgreSQL에 저장해요 | | |
| 데이터베이스 비밀번호를 숨겨요 | | |
| "회비 얼마예요?"에 모델이 답해요 | | |
| 운영진만 명단을 보게 해요 | | |

<details>
<summary>답 보기</summary>

| 하는 일 | AWS | GCP |
| --- | --- | --- |
| 신청 화면과 API를 컨테이너로 켜요 | ECS Express Mode | Cloud Run |
| 포스터 사진을 보관해요 | S3 | Cloud Storage |
| 신청자 명단을 PostgreSQL에 저장해요 | RDS | Cloud SQL |
| 데이터베이스 비밀번호를 숨겨요 | Secrets Manager | Secret Manager |
| "회비 얼마예요?"에 모델이 답해요 | Bedrock | Gemini platform |
| 운영진만 명단을 보게 해요 | IAM이 아니에요 | IAM이 아니에요 |

마지막 줄은 함정이에요. IAM은 클라우드 자원을 다루는 사람과 앱의 권한이에요. 서비스 손님의 로그인과 권한은 앱이 맡아요(FastAPI 13강).

</details>

### 2. 처음 보는 이름 찾기

블로그에서 이런 문장을 만났어요. "Vertex AI의 Agent Engine에 에이전트를 배포했어요." 그런데 콘솔에는 그 이름이 없어요. 구글은 2026년에 이름을 두 번 바꿨어요.

| 예전 이름 | 지금 이름 |
| --- | --- |
| Vertex AI | Gemini platform (중간에 Gemini Enterprise Agent Platform) |
| Agent Engine | Agent runtime |
| Agents for Amazon Bedrock | Bedrock Agents Classic (새 고객은 못 써요) |
| AWS App Runner | 새 고객은 못 써요. ECS Express Mode를 권해요 |

처음 보는 이름은 이 순서로 확인해요.

1. 무슨 일을 맡기는 서비스인지 한 문장으로 적어요.
2. [구글의 AWS, Azure, GCP 비교표](https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison)에서 짝을 찾아요.
3. 공식 문서 맨 위에 "새 고객을 받지 않아요"나 "이름이 바뀌었어요"가 있는지 봐요.

에이전트에게 물어볼 때도 3번은 사람이 해요. 모델은 배운 때까지의 이름만 알아서, 없어진 이름을 자신 있게 권해요.

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 콘솔에 만든 자원이 안 보여요 | 다른 리전이나 다른 프로젝트를 보고 있어요 | 화면 위쪽의 리전(AWS)과 프로젝트(GCP)를 확인해요 |
| 글에 나온 서비스가 콘솔에 없어요 | 이름이 바뀌었거나 새 고객을 안 받아요 | 공식 문서에서 지금 이름을 찾아요 |
| AWS 콘솔에 리전을 고르는 곳이 없어요 | 새 시작 화면으로 만든 계정이에요 | 2강의 "알림과 한도는 달라요"를 읽고 가입 방법을 정해요 |
| 원하는 모델이나 사양이 목록에 없어요 | 그 리전에 아직 없어요 | 지원 리전 표를 보고 리전을 바꿀지 정해요 |

## 강사용

<details>
<summary>출처와 다시 확인할 것</summary>

- 덱은 `python3 tools/gen.py slides`로 다시 만들어요.
- 이름은 2026-12-28에 확인했어요. [서비스 비교표](https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison), [Vertex AI에서 바뀐 이름](https://docs.cloud.google.com/gemini-enterprise-agent-platform/vertex-ai-name-changes), [Bedrock Agents Classic 안내](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-classic-maintenance-mode.html), [App Runner 안내](https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html), [AWS 서브넷](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html), [GCP VPC](https://docs.cloud.google.com/vpc/docs/vpc)
- 이 강의에는 명령이 없어요. 에이전트 실습은 3강부터예요.
- 덱의 콘솔 화면은 2026-12-28에 강사 계정에서 찍었어요. 계정 번호와 프로젝트 이름은 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트 실무 4강 · 작은 시연으로 확인받고 넘기기](../213-demo-handoff) · [커리큘럼](../README.md) · [다음: AWS와 GCP 2강 · 계정과 요금 사고 막기 →](../193-cloud-billing)

<!-- /curriculum:nav -->

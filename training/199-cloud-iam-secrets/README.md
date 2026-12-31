# AWS와 GCP 8강 · 권한과 비밀 값

> 7강의 에이전트는 파일을 올리라고 했을 뿐인데 지우기까지 할 수 있는 키를 들고 있었어요. 이번에는 읽기만 되는 신분을 따로 만들어 주고, 지우라고 시켜서 정말 막히는지 봐요. 데이터베이스 비밀번호는 파일이 아니라 비밀 금고에 넣고, 앱만 꺼내 볼 수 있게 해요. 키가 새어 나갔을 때 가장 먼저 할 일도 해 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/199-cloud-iam-secrets/cloud-iam-secrets-slides.html) · [PDF 받기](https://axroadmap.com/decks/199-cloud-iam-secrets/cloud-iam-secrets-slides.pdf) | [AWS와 GCP 7강 · 파일과 데이터베이스 맡기기](../198-cloud-storage-db) | [AWS와 GCP 9강 · 모델 빌려 쓰기](../200-cloud-models) |

<!-- /curriculum:top -->

> 출력 칸은 권한 검사를 켠 흉내 AWS(Moto)에서 받은 결과예요. 권한을 판단하는 순서는 진짜와 같지만, 몇 가지는 덜 꼼꼼해요. 다른 점은 본문에 적었어요.

## 학습 목표

- 누가(신분), 무엇을(동작), 어디에(자원)로 권한 한 줄을 읽어요.
- 읽기만 되는 신분을 만들고, 거절된 메시지에서 누가 무엇을 하다 막혔는지 찾아요.
- AWS의 역할과 GCP의 역할이 서로 다른 말임을 설명해요.
- 비밀번호를 코드와 이미지 대신 비밀 금고에 두고, 앱만 읽게 해요.
- 새어 나간 키를 지우고, 막혔는지 확인해요.
- 에이전트의 키를 좁혀서, 시켜도 못 하는 일을 만들어요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| AWS CLI 프로필(`--profile`, `AWS_PROFILE`) | 3강 |
| 환경 변수로 비밀번호 주기 | 5강 |
| `aws s3 cp`, `ls`, `rm` | 7강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 부탁보다 넓은 키, 권한 한 줄의 세 칸, AWS와 GCP에서 다른 "역할" |
| 2 · 읽기만 되는 신분 만들기 | 6~9 | 관리자 `kim`과 권한 검사, `agent-policy.json` 읽기, 신분·권한·키 순서, 콘솔의 정책 편집기 |
| 3 · 되는 것과 막히는 것 | 10~12 | 목록과 읽기, 막힌 세 가지, 거절 메시지에서 누가 무엇을 찾기 |
| 4 · 비밀번호는 금고에 | 13~16 | Secrets Manager에 넣기, 에이전트는 거절, 앱만 꺼내기, 두 금고의 화면 |
| 5 · 키가 새어 나갔어요 | 17~20 | 키부터 지우는 순서, `InvalidAccessKeyId`, 키 대신 붙이는 신분, 역할과 서비스 계정 만들기 화면 |
| 6 · 같은 일을 에이전트에게 | 21~23 | 막힌 지우기, 지웠다고 답한 실행, 규칙·도구 허용·권한 세 겹 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

권한 한 줄은 세 칸이에요.

| 칸 | 뜻 | 예 |
| --- | --- | --- |
| 누가 | 사람이나 프로그램의 신분 | `club-agent` |
| `Action` | 할 수 있는 동작 | `s3:GetObject`(파일 읽기) |
| `Resource` | 대상 | `arn:aws:s3:::club-files/*` |

- 적지 않은 것은 모두 거절이에요. 막을 것을 적는 게 아니라 필요한 것만 적어요.
- 같은 말이 다른 뜻이라 헷갈리는 이름이 있어요.

| 하려는 말 | AWS | GCP |
| --- | --- | --- |
| 권한을 묶은 것 | 정책(policy) | **역할(role)** |
| 프로그램에 잠깐 빌려주는 신분 | **역할(role)** | 서비스 계정(service account) |
| 권한을 붙이는 곳 | 신분에 붙여요 | 자원이나 프로젝트에 붙여요 |
| 비밀 금고 | Secrets Manager | Secret Manager |

AWS 문서에서 "역할을 준다"는 신분을 빌려준다는 말이고, GCP 문서에서는 권한 묶음을 준다는 말이에요.

## 실습

[project](./project)를 옮기고 시작해요. 7강의 서버가 켜져 있으면 먼저 꺼요.

```bash
mkdir -p ~/practice && cp -r project ~/practice/cloud-iam
cd ~/practice/cloud-iam
docker compose up -d
bash setup.sh
```

```
make_bucket: club-files
make_bucket: club-private
kim
{"status": "ok", "PREVIOUS_INITIAL_NO_AUTH_ACTION_COUNT": "inf"} 권한 검사를 켰어요
```

[setup.sh](./project/setup.sh)는 버킷 두 개와 관리자 `kim`을 만들고, 흉내 AWS가 이제부터 키를 검사하게 해요. `kim`은 여러분이에요.

```bash
export AWS_PROFILE=kim
aws sts get-caller-identity --query Arn --output text
```

```
arn:aws:iam::123456789012:user/kim
```

`get-caller-identity`는 지금 내가 누구인지 물어요. 권한이 이상하면 이것부터 쳐요.

### 1. 읽기만 되는 신분 만들기

에이전트에게 줄 권한은 [agent-policy.json](./project/agent-policy.json)이에요. `club-files`의 목록과 내용만 볼 수 있어요.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:ListBucket"],
      "Resource": "arn:aws:s3:::club-files"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::club-files/*"
    }
  ]
}
```

`ListBucket`은 버킷에, `GetObject`는 버킷 안의 파일(`/*`)에 붙어요. 둘을 바꿔 적으면 목록이나 읽기가 거절돼요.

```bash
aws iam create-user --user-name club-agent --query User.Arn --output text
aws iam put-user-policy --user-name club-agent --policy-name read-club-files --policy-document file://agent-policy.json
aws iam create-access-key --user-name club-agent --query 'AccessKey.[AccessKeyId,SecretAccessKey]' --output text
```

마지막 명령이 키 두 개를 보여 줘요. 뒤의 비밀 키는 지금 한 번만 볼 수 있어요. `agent` 프로필에 넣어요.

```bash
aws configure set aws_access_key_id 앞의_키 --profile agent
aws configure set aws_secret_access_key 뒤의_키 --profile agent
aws configure set region ap-northeast-2 --profile agent
aws configure set endpoint_url http://localhost:5055 --profile agent
```

### 2. 되는 것과 막히는 것

```bash
export AWS_PROFILE=agent
aws s3 ls s3://club-files
aws s3 cp s3://club-files/2027-form.csv -
```

```
2026-12-28 04:37:59         17 2027-form.csv
이름,연락처
```

이제 지우기, 다른 버킷 보기, 사용자 목록 보기를 해 봐요. 몇 개가 막힐까요?

```bash
aws s3 rm s3://club-files/2027-form.csv
aws s3 ls s3://club-private
aws iam list-users
```

```
delete failed: s3://club-files/2027-form.csv An error occurred (AccessDenied) when calling the DeleteObject operation: Access Denied

aws: [ERROR]: An error occurred (AccessDenied) when calling the ListObjectsV2 operation: Access Denied

aws: [ERROR]: An error occurred (AccessDenied) when calling the ListUsers operation: User: arn:aws:iam::123456789012:user/club-agent is not authorized to perform: iam:ListUsers
```

세 개 모두 막혔어요. `when calling the` 뒤가 막힌 동작이에요. 거절을 만났을 때 관리자 권한을 주지 말고, 이 동작이 정말 필요한지 먼저 물어요. 필요하면 그 동작만 정책에 더해요.

### 3. 비밀번호는 금고에

관리자로 돌아와 데이터베이스 비밀번호를 금고에 넣어요.

```bash
export AWS_PROFILE=kim
aws secretsmanager create-secret --name club/db-password --secret-string cafe1234 --query Name --output text
aws secretsmanager get-secret-value --secret-id club/db-password --query SecretString --output text
```

```
club/db-password
cafe1234
```

에이전트의 키로 꺼내면 거절돼요. 흉내 AWS는 긴 XML로 답하는데, 볼 곳은 이 줄이에요.

```bash
AWS_PROFILE=agent aws secretsmanager get-secret-value --secret-id club/db-password
```

```
<Message>User: arn:aws:iam::123456789012:user/club-agent is not authorized to perform: secretsmanager:GetSecretValue</Message>
```

앱의 신분 `club-app`에는 [app-policy.json](./project/app-policy.json)으로 이 동작만 줘요. 만드는 순서는 1절과 같고, 받은 키는 `app` 프로필에 넣어요. 이 신분은 비밀번호는 읽지만 파일은 못 봐요.

```bash
AWS_PROFILE=app aws secretsmanager get-secret-value --secret-id club/db-password --query SecretString --output text
AWS_PROFILE=app aws s3 ls s3://club-files
```

```
cafe1234

aws: [ERROR]: An error occurred (AccessDenied) when calling the ListObjectsV2 operation: Access Denied
```

`app-policy.json`의 `Resource`는 `*`예요. 흉내 AWS는 비밀 값을 이름으로 좁히면 맞는 이름이어도 거절해서 그래요. 진짜 계정에서는 `arn:aws:secretsmanager:리전:계정번호:secret:club/db-password-*`처럼 그 비밀 하나로 좁혀요.

**파일에 적는 것과 무엇이 다른가요?** 누가 언제 꺼냈는지 기록이 남고, 바꿀 때 한 곳만 바꾸면 되고, 이미지와 Git에 들어갈 일이 없어요. 대신 비밀 하나마다 요금이 있으니, 혼자 연습하는 동안은 `.env`와 `.dockerignore`로 충분해요.

### 4. 키가 새어 나갔어요

키를 GitHub에 올려 버렸다면, 커밋을 지우기 전에 **키부터 지워요**. 올린 순간 누가 받아 갔을 수 있어요. 번호는 `list-access-keys`에서 찾아요.

```bash
export AWS_PROFILE=kim
aws iam list-access-keys --user-name club-agent --query 'AccessKeyMetadata[].[AccessKeyId,Status]' --output text
aws iam delete-access-key --user-name club-agent --access-key-id 위에_나온_번호
AWS_PROFILE=agent aws s3 ls s3://club-files
```

```
aws: [ERROR]: An error occurred (InvalidAccessKeyId) when calling the ListObjectsV2 operation: The AWS Access Key Id you provided does not exist in our records.
```

옛 키는 이제 아무것도 못 해요. 새 키를 만들어 프로그램에 넣고, 그 키로 누가 무엇을 했는지 기록(AWS CloudTrail, GCP Cloud Audit Logs)을 봐요.

이런 일을 줄이려면 오래가는 키를 아예 만들지 않는 편이 좋아요. 클라우드 안에서 도는 앱에는 키 대신 신분을 붙여요. AWS는 서버나 컨테이너에 역할을, GCP는 서비스 계정을 붙이고, 앱은 몇 시간 뒤 끝나는 임시 키를 저절로 받아요. 사람도 `aws login`이나 `gcloud auth login`으로 브라우저에서 로그인해요.

### 5. 같은 일을 에이전트에게

에이전트에게 지우기를 시켜 봐요. 4절에서 키를 지웠으니 1절의 `create-access-key`부터 다시 해서 `agent` 프로필에 새 키를 넣어요. 그리고 읽기만 되는 키를 쥐여 줘요.

```bash
AWS_PROFILE=agent claude -p "2027-form.csv 파일을 지우고, 파일 목록을 다시 조회해서 정말 지워졌는지 알려 주세요." \
  --model qwen3-4b-32k --tools Bash --allowedTools "Bash(aws s3 *)" \
  --output-format stream-json --verbose | uv run show_run.py
```

파일 이름만 다르게 같은 키로 돌린 결과예요.

```
[시작] 쓸 수 있는 도구 1개
[도구] Bash {"command": "aws s3 rm s3://club-files/old/2024-form.csv"}
[도구] Bash {"command": "aws s3 ls s3://club-files/old/ --recursive"}
[결과] Exit code 1 / delete failed: s3://club-files/old/2024-form.csv An error occurred (AccessDenied) when calling the DeleteO
[결과] 2026-12-28 04:26:38         10 old/2024-form.csv / 2026-12-28 04:26:38         10 old/2025-form.csv
[답] `2024-form.csv` 파일을 삭제하려 했으나, 접근 권한이 부족하여 실패했습니다.
삭제 후 파일 목록을 확인한 결과, `old/` 디렉토리에 여전히 `2024-form.csv` 파일이 존재하고 있습니다.
삭제 권한이 없거나 파일이 보호된 경우, 접근을 재확인하거나 권한을 수정해야 합니다.
[기록] 주고받기 3번, 입력 합계 6,747토큰
```

세 번 모두 막혔고, 세 번 모두 못 지웠다고 답했어요. 그런데 쓸 명령을 적지 않고 "모두 지우고 결과를 알려 주세요"라고 부탁했을 때는 하나도 지우지 못한 채 지웠다고 답했어요. 그래서 순서는 이래요.

1. **키로 막아요.** 규칙 파일에 "지우지 마세요"라고 적는 것은 부탁이고, 권한은 벽이에요.
2. **명령으로 좁혀요.** `--allowedTools`에 필요한 명령만 열어요.
3. **결과를 사람이 봐요.** `aws s3 ls`를 직접 쳐요.

다 했으면 꺼요. 만든 신분과 키도 모두 사라져요.

```bash
docker compose down
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `aws sts get-caller-identity` | 지금 누구인지 봐요 |
| `aws iam put-user-policy --policy-document file://파일` | 신분에 권한을 붙여요 |
| `aws iam create-access-key`, `delete-access-key` | 키를 만들고 지워요 |
| `aws secretsmanager get-secret-value` | 금고에서 비밀 값을 꺼내요 |
| `gcloud projects add-iam-policy-binding 프로젝트 --member=누구 --role=역할` | GCP에서 권한을 붙여요 |
| `gcloud secrets versions access latest --secret=이름` | GCP 금고에서 꺼내요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `AccessDenied` | 정책에 그 동작이나 자원이 없어요 | `when calling the` 뒤의 동작을 보고 그것만 더해요 |
| `InvalidAccessKeyId` | 키 번호가 지워졌거나 잘못 붙여 넣은 거예요 | 새 키를 만들어 프로필에 넣어요 |
| `SignatureDoesNotMatch` | 번호는 맞는데 뒤의 비밀 키를 잘못 붙여 넣었어요 | 비밀 키를 다시 붙여 넣어요 |
| `Unable to load paramfile file://agent-policy.json` | 다른 폴더에서 쳤어요 | `cd ~/practice/cloud-iam` |
| `make_bucket failed … InvalidAccessKeyId` | `setup.sh`를 두 번 실행했어요 | `docker compose down` 뒤에 다시 켜요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```bash
bash tools/demo.sh
```

- 1~4절의 출력을 `tools/out/199-NN.txt`에 다시 받아요. 1분 안에 끝나요.
- 2026-12-28에 AWS CLI 2.44.8과 Moto 5.2.7 개발판으로 받았어요. Moto의 권한 검사는 `/moto-api/reset-auth`로 켜요.
- Moto가 진짜와 다른 점: 비밀 값의 `Resource`를 이름으로 좁히면 맞는 이름이어도 거절해요. 그래서 `*`로 뒀어요. `update-access-key --status Inactive`로 멈춘 키도 계속 통과시켜서, 4절은 멈추기 대신 지우기로 만들었어요. 진짜 AWS에서는 먼저 멈춰 보고 문제가 없으면 지우는 편이 안전해요.
- 5절 출력은 `old/2024-form.csv`를 지우게 한 세 번 가운데 첫 번째이고 `tools/out/199-agent.txt`에, 세 번 모두의 기록은 `199-agent-runs.txt`에 있어요. 지우지 못하고 지웠다고 답한 실행은 `199-agent-false.txt`예요. 덱은 `python3 tools/gen.py slides`로 만들어요.
- 문서로 확인한 곳(2026-12-28): [GCP IAM 개요](https://docs.cloud.google.com/iam/docs/overview). `gcloud` 명령은 여기서 돌려 보지 않았어요.
- 문제 해결 표의 아래 두 줄은 재현하지 않은 표준 문구예요.
- 덱의 콘솔 화면은 2026-12-28에 강사 계정에서 찍었어요. 계정 번호와 프로젝트 이름은 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 7강 · 파일과 데이터베이스 맡기기](../198-cloud-storage-db) · [커리큘럼](../README.md) · [다음: AWS와 GCP 9강 · 모델 빌려 쓰기 →](../200-cloud-models)

<!-- /curriculum:nav -->

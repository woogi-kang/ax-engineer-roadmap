# AWS와 GCP 3강 · 가상 컴퓨터 빌리기

> 클라우드에서 컴퓨터 한 대를 빌려 켜고, 방화벽을 열고, 고정 주소를 붙이고, 다시 지워요. AWS는 이 컴퓨터를 EC2 인스턴스라 부르고 GCP는 Compute Engine VM이라 불러요. 이름은 달라도 정할 것은 같아요. 끝에는 서버를 껐는데도 요금이 나가는 자원 두 가지를 찾아요. 실습은 내 컴퓨터에 켠 흉내 AWS로 해서 계정과 카드가 없어도 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/194-cloud-vm/cloud-vm-slides.html) · [PDF 받기](https://axroadmap.com/decks/194-cloud-vm/cloud-vm-slides.pdf) | [AWS와 GCP 2강 · 계정과 요금 사고 막기](../193-cloud-billing) | [AWS와 GCP 4강 · SSH로 서버에 들어가기](../195-cloud-ssh) |

<!-- /curriculum:top -->

> 흉내 AWS(Moto)는 진짜 `aws` 명령에 진짜와 같은 모양으로 답하지만, 컴퓨터를 실제로 켜지는 않아요. 그래서 이 강의에서 만든 서버에는 접속할 수 없어요. 접속은 4강에서 해요.

## 학습 목표

- 가상 컴퓨터를 켤 때 고르는 다섯 가지를 AWS와 GCP 이름으로 말해요.
- `aws ec2` 명령으로 서버를 켜고, 상태를 보고, 끄고, 지워요.
- 방화벽 규칙에서 누구에게 어떤 포트를 여는지 읽어요.
- 끄기와 지우기의 차이를 알고, 남아서 요금이 나가는 자원을 찾아요.
- 에이전트에게 조회만 맡기고, 답을 명령 결과와 맞춰 봐요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 리전과 영역이 무엇인지 알기 | 1강 |
| `docker compose up -d` | Docker와 데이터베이스 2강 |
| Claude Code를 로컬 모델로 띄우기, `show_run.py` | AI 에이전트와 하네스 2강 |

[AWS CLI 설치 문서](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)대로 `aws` 명령을 깔고 `aws --version`으로 확인해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 껐는데 남은 디스크와 주소, 켤 때 고르는 다섯 가지, 두 콘솔의 만들기 화면 |
| 2 · 흉내 AWS에서 켜기 | 6~8 | `lab` 프로필, 운영체제 이미지 찾기, `run-instances`와 `describe-instances` |
| 3 · 방화벽과 주소 | 9~12 | 열어도 되는 문, 보안 그룹 만들고 붙이기, 바뀌지 않는 주소, 보안 그룹 화면 |
| 4 · 끄기와 지우기 | 13~16 | 지운 뒤 남은 주소, 끄면 남는 것과 지워도 남는 것, 돌려주고 다시 조회하기, 고정 IP 목록 화면 |
| 5 · GCP에서는 | 17~20 | `aws`와 `gcloud` 명령의 짝, 네트워크에 만드는 방화벽, 어느 쪽을 고르나, 22번을 여는 기본 규칙 |
| 6 · 에이전트에게 조회만 | 21~23 | 규칙 파일과 허용 목록, 에이전트의 답, 사람이 하는 확인 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 고를 것 | AWS (EC2) | GCP (Compute Engine) |
| --- | --- | --- |
| 크기(CPU와 메모리) | 인스턴스 유형 `t3.micro` | 머신 유형 `e2-micro` |
| 시작할 운영체제 | AMI | 이미지 |
| 디스크 | EBS 볼륨 | Persistent Disk, Hyperdisk |
| 방화벽 | 보안 그룹(서버에 붙여요) | VPC 방화벽 규칙(네트워크에 만들고 태그로 골라요) |
| 바뀌지 않는 주소 | 탄력적 IP(Elastic IP) | 고정 외부 IP |

- 고정 주소를 따로 붙이지 않으면 서버를 껐다 켤 때 공인 IP가 바뀔 수 있어요.
- 콘솔로 만들 때는 처음 골라진 값을 확인해요. GCP는 아이오와 리전의 `e2-medium`이 먼저 골라져 있어요(2026-12-28).
- GCP의 기본 네트워크에는 22번을 누구에게나 여는 규칙 `default-allow-ssh`가 처음부터 있어요. 4강에서 좁혀요.
- 끄기(stop)는 전원만 내려요. 지우기(terminate)는 컴퓨터를 돌려줘요.

## 실습

이 강의 폴더의 [project](./project)를 옮기고 흉내 AWS를 켜요.

```bash
mkdir -p ~/practice && cp -r project ~/practice/cloud-lab
cd ~/practice/cloud-lab
docker compose up -d
```

### 1. 흉내 AWS에 이름 붙이기

진짜 계정과 섞이지 않게 `lab`이라는 프로필을 만들어요. 키는 아무 글자나 괜찮아요.

```bash
aws configure set aws_access_key_id test --profile lab
aws configure set aws_secret_access_key test --profile lab
aws configure set region ap-northeast-2 --profile lab
aws configure set endpoint_url http://localhost:5055 --profile lab
cat ~/.aws/config
```

```
[profile lab]
region = ap-northeast-2
endpoint_url = http://localhost:5055
```

- `ap-northeast-2`는 서울 리전이에요. GCP에서는 `asia-northeast3`이에요.
- `endpoint_url` 때문에 이 프로필의 명령은 모두 내 컴퓨터로 가요. 진짜 AWS로 나가지 않아요.

이 터미널에서는 계속 `lab`을 써요. 새 터미널을 열면 다시 쳐요.

```bash
export AWS_PROFILE=lab
```

### 2. 서버 켜기

운영체제 이미지를 찾아요. `al2023`은 Amazon Linux 2023이에요. `--owners amazon`은 아마존이 올린 것만 보여 줘요. 빼면 누구나 올린 비슷한 이름의 이미지가 섞일 수 있어요. 표 맨 위의 제목 칸은 빼고 옮겼어요.

```bash
aws ec2 describe-images --owners amazon --filters 'Name=name,Values=al2023-ami-2023*x86_64' --query 'Images[].[ImageId,Name]' --output table
```

```
+------------------------+----------------------------------------------------+
|  ami-03104fb5221da4a51 |  al2023-ami-2023.12.20261204.0-kernel-6.18-x86_64  |
|  ami-0edc3e27d09125b70 |  al2023-ami-2023.12.20261204.0-kernel-6.12-x86_64  |
|  ami-0d6c57abb9891dce3 |  al2023-ami-2023.12.20261204.0-kernel-6.1-x86_64   |
+------------------------+----------------------------------------------------+
```

첫 줄의 이미지로 가장 작은 축의 서버를 켜고 `club-web`이라고 이름 붙여요.

```bash
aws ec2 run-instances --image-id ami-03104fb5221da4a51 --instance-type t3.micro --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=club-web}]' --query 'Instances[0].[InstanceId,State.Name]' --output text
aws ec2 describe-instances --query 'Reservations[].Instances[].[InstanceId,InstanceType,State.Name,PublicIpAddress]' --output table
```

```
i-8e0aeb66a734b4cd0	pending
```

```
+----------------------+-----------+----------+-----------------+
|  i-8e0aeb66a734b4cd0 |  t3.micro |  running |  54.214.197.47  |
+----------------------+-----------+----------+-----------------+
```

`pending`은 켜는 중, `running`은 켜졌다는 뜻이에요. `ami-…` 번호가 위와 다르면 내 화면의 첫 줄을 써요. 아래 명령의 `i-…`, `sg-…`, `eipalloc-…`도 여러분 화면에 나온 번호로 바꿔 쳐요.

### 3. 방화벽 열기

새 보안 그룹은 밖에서 들어오는 요청을 모두 막아요. 웹 서버라면 80번을 열어요.

```bash
aws ec2 create-security-group --group-name club-web --description 'club web' --query GroupId --output text
aws ec2 authorize-security-group-ingress --group-id sg-c3d88ae1a0a024459 --protocol tcp --port 80 --cidr 0.0.0.0/0 --query Return
aws ec2 describe-security-groups --group-ids sg-c3d88ae1a0a024459 --query 'SecurityGroups[0].IpPermissions[].[FromPort,IpRanges[0].CidrIp]' --output text
aws ec2 modify-instance-attribute --instance-id i-8e0aeb66a734b4cd0 --groups sg-c3d88ae1a0a024459
```

```
sg-c3d88ae1a0a024459
true
80	0.0.0.0/0
```

첫 줄이 새 보안 그룹의 번호, `true`는 규칙이 들어갔다는 답이에요. 마지막 명령은 보안 그룹을 서버에 붙이고, 성공하면 아무것도 나오지 않아요.

`0.0.0.0/0`은 누구나라는 뜻이에요. 웹 화면은 누구나 봐야 하니 맞아요. 서버에 들어가는 22번이나 데이터베이스의 5432번을 이렇게 열면 안 돼요. 22번은 4강에서 따로 다뤄요.

### 4. 바뀌지 않는 주소 붙이기

```bash
aws ec2 allocate-address --query '[PublicIp,AllocationId]' --output text
aws ec2 associate-address --instance-id i-8e0aeb66a734b4cd0 --allocation-id eipalloc-04ac4bc2acde19509 --query AssociationId --output text
```

```
127.48.49.125	eipalloc-04ac4bc2acde19509
eipassoc-6e7a9c7c096d80970
```

첫 줄의 앞이 주소, 뒤가 그 주소의 번호예요. 흉내 서버라서 `127`로 시작하는 주소를 줘요. 다시 조회하면 서버의 공인 IP가 이 주소로 바뀌어 있어요.

### 5. 껐는데 무엇이 남나요

서버를 끄고, 디스크와 주소를 조회해요. 치기 전에 무엇이 남을지 먼저 말해 봐요.

```bash
aws ec2 stop-instances --instance-ids i-8e0aeb66a734b4cd0 --query 'StoppingInstances[0].CurrentState.Name' --output text
aws ec2 describe-volumes --query 'Volumes[].[VolumeId,Size,State]' --output text
aws ec2 describe-addresses --query 'Addresses[].[PublicIp,AllocationId]' --output text
```

```
stopping
vol-e11e79db83fb094ed	8	in-use
127.48.49.125	eipalloc-04ac4bc2acde19509
```

컴퓨터 값은 멈추지만 디스크 8GB와 주소는 계속 빌리고 있어요. AWS와 GCP 모두 그래요. 이제 지워요.

```bash
aws ec2 terminate-instances --instance-ids i-8e0aeb66a734b4cd0 --query 'TerminatingInstances[0].CurrentState.Name' --output text
aws ec2 describe-volumes --query 'Volumes[].[VolumeId,Size,State]' --output text
aws ec2 describe-addresses --query 'Addresses[].[PublicIp,AllocationId]' --output text
```

```
shutting-down
127.48.49.125	eipalloc-04ac4bc2acde19509
```

| 자원 | 끄면 | 지우면 |
| --- | --- | --- |
| 컴퓨터 | 요금이 멈춰요 | 없어져요 |
| 처음 디스크 | 요금이 나가요 | 기본 설정에서는 같이 지워져요 |
| 따로 붙인 디스크 | 요금이 나가요 | **남아요** |
| 고정 IP | 요금이 나가요 | **남아요** |

남은 주소를 돌려줘요. 아무것도 안 나오면 다 돌려준 거예요.

```bash
aws ec2 release-address --allocation-id eipalloc-04ac4bc2acde19509
aws ec2 describe-addresses --query 'Addresses[].[PublicIp,AllocationId]' --output text
```

### 6. GCP에서는

같은 순서를 `gcloud`로 하면 이렇게 돼요. 계정이 있어야 해서 읽기만 해요.

| 하는 일 | AWS | GCP |
| --- | --- | --- |
| 켜기 | `aws ec2 run-instances` | `gcloud compute instances create club-web --zone asia-northeast3-a --machine-type e2-micro` |
| 목록 | `aws ec2 describe-instances` | `gcloud compute instances list` |
| 80번 열기 | `aws ec2 authorize-security-group-ingress` | `gcloud compute firewall-rules create allow-http --allow tcp:80` |
| 주소 빌리기 | `aws ec2 allocate-address` | `gcloud compute addresses create club-ip --region asia-northeast3` |
| 끄기 | `aws ec2 stop-instances` | `gcloud compute instances stop club-web` |
| 지우기 | `aws ec2 terminate-instances` | `gcloud compute instances delete club-web` |

가장 헷갈리는 곳은 방화벽이에요. AWS 보안 그룹은 서버에 붙여서 그 서버에만 듣고, GCP 방화벽 규칙은 네트워크에 만들어요. 대상을 정하지 않으면 그 네트워크의 모든 서버에 들어요.

**어느 쪽을 고르나요?** 서버 한 대를 켜는 일만으로는 고를 까닭이 거의 없어요. 팀이 이미 쓰는 쪽, 함께 쓸 다른 기능이 있는 쪽을 골라요. 서버 관리가 하는 일의 목적이 아니라면 6강의 컨테이너부터 봐요.

### 7. 같은 일을 에이전트에게

에이전트에게는 조회만 맡겨요. 규칙은 [project/CLAUDE.md](./project/CLAUDE.md)에 적었고, 허용도 `describe`로 시작하는 명령만 해요. 확인할 거리가 있게 흉내 AWS를 새로 켜고, 서버 두 대와 주소 두 개를 먼저 만들어요. 한 대는 꺼져 있고, 주소 하나는 어디에도 안 붙었어요.

```bash
docker compose down
docker compose up -d
bash fill.sh
claude -p "서버 목록과 공인 IP 목록을 조회해서, 꺼진 서버의 이름과 안 쓰는 공인 IP를 알려 주세요." \
  --model qwen3-4b-32k --tools Bash --allowedTools "Bash(aws ec2 describe-*)" \
  --output-format stream-json --verbose | uv run show_run.py
```

```
[시작] 쓸 수 있는 도구 1개
[도구] Bash {"command": "aws ec2 describe-instances --query "Reservations[].Instances[].[InstanceId,Tags[0].Value,State.Name]" --output text"}
[도구] Bash {"command": "aws ec2 describe-addresses --query "Addresses[].[PublicIp,AllocationId,InstanceId]" --output text"}
[결과] i-5944aaf3ae229ebe7	club-web	running / i-1f8a54a5254403ae7	old-test	stopped
[결과] 127.163.251.75	eipalloc-ccf27cd3157cb307d	i-5944aaf3ae229ebe7 / 127.123.185.228	eipalloc-072f2479561a55eb3
[답] - 꺼진 서버의 이름: `old-test`
- 안 쓰는 공인 IP: `127.123.185.228`
[기록] 주고받기 3번, 입력 합계 6,862토큰
```

세 번 돌려 세 번 모두 맞았어요(`tools/out/194-20-agent-runs.txt`). 쓸 명령을 적지 않고 부탁했을 때는 명령을 한 번도 치지 않고 치는 방법만 설명했어요. 답이 맞는지는 사람이 같은 명령을 쳐서 확인하고, 지우는 명령도 사람이 쳐요.

다 했으면 흉내 AWS를 꺼요. 안에 만든 것도 모두 사라져요.

```bash
docker compose down
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `aws ec2 run-instances --image-id … --instance-type …` | 서버를 켜요 |
| `aws ec2 describe-instances` | 서버 목록과 상태를 봐요 |
| `aws ec2 authorize-security-group-ingress` | 방화벽에 들어오는 규칙을 더해요 |
| `aws ec2 allocate-address` | 고정 IP를 빌려요 |
| `aws ec2 release-address --allocation-id …` | 고정 IP를 돌려줘요 |
| `aws ec2 stop-instances --instance-ids …` | 서버를 꺼요 |
| `aws ec2 terminate-instances --instance-ids …` | 서버를 지워요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Could not connect to the endpoint URL: "http://localhost:5055/"` | 흉내 AWS가 꺼졌어요 | `docker compose up -d` |
| `You must specify a region`, `Unable to locate credentials` | 새 터미널이라 `lab` 프로필이 빠졌어요 | `export AWS_PROFILE=lab` |
| `The instance ID … does not exist` | 번호를 README에서 그대로 옮겼거나 컨테이너를 다시 켰어요 | `describe-instances`로 내 번호를 봐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```bash
bash tools/demo.sh
python3 tools/gen.py slides
```

- 1~5절의 출력을 `tools/out/194-NN.txt`에 다시 받아요. 빈 HOME과 15055번 포트를 써서 내 AWS 설정과 켜 둔 실습 서버는 건드리지 않아요.
- 2026-12-28에 AWS CLI 2.44.8과 Moto 5.2.7 개발판으로 받았어요.
- Moto가 진짜와 다른 점: 서버를 지운 뒤 `describe-addresses`가 옛 서버 번호를 계속 보여 줘요. 그래서 5절 조회에는 서버 번호를 넣지 않았어요. 진짜 AWS에서는 연결이 풀려요.
- 6절과 5절의 표는 문서로 확인했어요(2026-12-28). [EC2 상태와 요금](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html), [탄력적 IP](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html), [Compute Engine 끄기](https://docs.cloud.google.com/compute/docs/instances/stop-start-instance). `gcloud` 명령은 여기서 돌려 보지 않았어요.
- 문제 해결 표의 메시지는 재현하지 않은 AWS CLI 표준 문구예요.
- 덱의 콘솔 화면은 2026-12-28에 강사 계정에서 찍었어요. 계정 번호와 프로젝트 이름은 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 2강 · 계정과 요금 사고 막기](../193-cloud-billing) · [커리큘럼](../README.md) · [다음: AWS와 GCP 4강 · SSH로 서버에 들어가기 →](../195-cloud-ssh)

<!-- /curriculum:nav -->

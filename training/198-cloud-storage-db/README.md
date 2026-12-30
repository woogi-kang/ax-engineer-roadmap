# AWS와 GCP 7강 · 파일과 데이터베이스 맡기기

> 컨테이너를 지우면 그 안에 저장한 사진과 주문도 같이 사라져요. 그래서 파일은 객체 저장소에, 표는 관리형 데이터베이스에 맡겨요. 같은 포스터를 AWS의 S3와 GCP의 Cloud Storage에 올려 보며 명령이 얼마나 닮았는지 보고, 앱 코드는 그대로 둔 채 데이터베이스만 옮겨요. 두 저장소 모두 내 컴퓨터에 흉내 서버로 켜서 계정과 카드가 없어도 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/198-cloud-storage-db/cloud-storage-db-slides.html) · [PDF 받기](https://axroadmap.com/decks/198-cloud-storage-db/cloud-storage-db-slides.pdf) | [AWS와 GCP 6강 · 컨테이너로 배포하기](../197-cloud-deploy) | [AWS와 GCP 8강 · 권한과 비밀 값](../199-cloud-iam-secrets) |

<!-- /curriculum:top -->

> 출력 칸은 진짜 `aws`와 `gcloud` 명령을 흉내 서버(Moto, fake-gcs-server)에 보내 받은 결과예요. 데이터베이스는 PostgreSQL 18 컨테이너예요.

## 학습 목표

- 파일, 표, 서버 디스크 가운데 무엇을 어디에 둘지 골라요.
- `aws s3`와 `gcloud storage`로 같은 파일을 올리고, 두 명령의 짝을 말해요.
- 파일을 공개하지 않고, 기한이 있는 주소로 필요한 사람에게만 열어요.
- `pg_dump`로 데이터를 옮기고 `DSN`의 `host`만 바꿔 앱을 새 데이터베이스에 붙여요.
- 관리형 데이터베이스가 대신해 주는 일과 그대로 내 몫인 일을 나눠요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| AWS CLI와 `lab` 프로필 | 3강 |
| `cafe-api` 이미지 만들기 | 5강 |
| `SELECT`, `INSERT`, 표 보기 | Docker와 데이터베이스 과목 |

`gcloud` 명령은 [설치 문서](https://docs.cloud.google.com/sdk/docs/install-sdk)대로 깔아요. 로그인은 하지 않아도 돼요. 깔지 않고 2절을 읽기만 해도 괜찮아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 컨테이너와 함께 사라지는 파일, 무엇을 어디에 맡기나, 버킷과 객체 이름 |
| 2 · S3에 올리기 | 6~12 | `mb`·`cp`·`ls`, 키 없이 부르면 403, 기한 있는 주소와 기한이 끝난 화면, 비워야 지워지는 버킷, 공개 막기 화면 |
| 3 · Cloud Storage에 올리기 | 13~15 | `gcloud`를 흉내 서버로 돌리기, 같은 포스터 올리기, 명령 짝 표 |
| 4 · 데이터베이스 옮기기 | 16~19 | `DSN`의 `host`, 표시로 넣은 쑥라떼, `pg_dump`, 옛 데이터베이스 끄고 확인하기 |
| 5 · 맡기면 달라지는 것 | 20~22 | 맡아 주는 일과 내 몫, 고르는 순서 세 가지, 두 콘솔의 만들기 화면 |
| 6 · 같은 일을 에이전트에게 | 23~25 | `CLAUDE.md`에 적은 명령, 세 번 돌린 결과, 사람이 볼 두 가지 |
| 정리 | 26~28 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 맡길 것 | AWS | GCP | 알맞은 때 |
| --- | --- | --- | --- |
| 파일(객체 저장소) | S3 | Cloud Storage | 사진, 포스터, 백업 |
| PostgreSQL, MySQL | RDS, Aurora | Cloud SQL, AlloyDB | 주문, 회원처럼 서로 이어진 표 |
| 문서 데이터베이스 | DynamoDB | Firestore | 열쇠 하나로 빨리 찾는 값 |
| 서버 디스크 | EBS | Persistent Disk | 서버 한 대가 쓰는 파일 |

- **버킷**은 파일을 담는 통이에요. 이름은 두 곳 모두 전 세계에서 하나뿐이어야 해요. `club-files`는 실제로는 누가 이미 쓰고 있을 이름이에요.
- 객체 저장소에는 진짜 폴더가 없어요. `photos/poster.txt` 전체가 파일 이름이에요.

## 실습

[project](./project)를 옮기고 두 흉내 서버를 켜요. 3강의 `cloud-lab`이 켜져 있으면 먼저 그 폴더에서 `docker compose down`으로 꺼요.

```bash
mkdir -p ~/practice && cp -r project ~/practice/cloud-files
cd ~/practice/cloud-files
docker compose up -d
export AWS_PROFILE=lab
```

### 1. S3에 올리기

```bash
aws s3 mb s3://club-files
aws s3 cp poster.txt s3://club-files/photos/poster.txt --no-progress
aws s3 ls s3://club-files --recursive
```

```
make_bucket: club-files
upload: ./poster.txt to s3://club-files/photos/poster.txt
2026-12-28 04:40:04         27 photos/poster.txt
```

주소를 알면 누구나 볼 수 있을까요? 키 없이 불러요.

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:5055/club-files/photos/poster.txt
```

```
403
```

새 버킷은 공개되지 않은 채로 만들어져요. 버킷을 통째로 공개하지 말고, 볼 사람에게 기한이 있는 주소를 줘요.

```bash
aws s3 presign s3://club-files/photos/poster.txt --expires-in 600
```

```
http://localhost:5055/club-files/photos/poster.txt?X-Amz-Algorithm=AWS4-HMAC-SHA256&…&X-Amz-Expires=600&X-Amz-SignedHeaders=host&X-Amz-Signature=525ae8d0…
```

따옴표로 감싸서 불러요. 주소에 `&`가 있어서 따옴표가 없으면 중간에서 잘려요.

```bash
curl "여기에_나온_주소"
```

```
동아리 모집 포스터
```

`--expires-in 600`은 600초예요. 명령으로 만들면 길어도 7일이에요. 임시 키로 만든 주소는 그 키가 끝날 때 함께 끝나요. 주소를 받은 사람은 누구에게나 다시 넘길 수 있으니 기한은 짧게 줘요. 흉내 서버는 기한이 지난 주소도 열어 줘요. 진짜 S3에서는 `AccessDenied`가 나오고, 그 아래 `Message`에 `Request has expired`라고 적혀 있어요. 덱에 그 화면이 있어요.

버킷은 비워야 지워져요.

```bash
aws s3 rb s3://club-files
aws s3 rm s3://club-files/photos/poster.txt
aws s3 rb s3://club-files
```

```
remove_bucket failed: s3://club-files An error occurred (BucketNotEmpty) when calling the DeleteBucket operation: The bucket you tried to delete is not empty
delete: s3://club-files/photos/poster.txt
remove_bucket: club-files
```

### 2. 같은 일을 Cloud Storage에

이 터미널에서 `gcloud`가 흉내 서버를 보게 해요. 로그인 정보도 쓰지 않게 해요.

```bash
export CLOUDSDK_CORE_PROJECT=club-demo
export CLOUDSDK_AUTH_DISABLE_CREDENTIALS=true
export CLOUDSDK_API_ENDPOINT_OVERRIDES_STORAGE=http://localhost:4443/
gcloud storage buckets create gs://club-files --location=asia-northeast3
gcloud storage cp poster.txt gs://club-files/photos/poster.txt
gcloud storage ls gs://club-files/photos/
gcloud storage cat gs://club-files/photos/poster.txt
```

```
Creating gs://club-files/...
Copying file://poster.txt to gs://club-files/photos/poster.txt
gs://club-files/photos/poster.txt
동아리 모집 포스터
```

`s3://`가 `gs://`로, `aws s3`가 `gcloud storage`로 바뀌었을 뿐이에요.

| 하는 일 | AWS | GCP |
| --- | --- | --- |
| 버킷 만들기 | `aws s3 mb s3://이름` | `gcloud storage buckets create gs://이름` |
| 올리기 | `aws s3 cp` | `gcloud storage cp` |
| 목록 | `aws s3 ls` | `gcloud storage ls` |
| 기한 있는 주소 | `aws s3 presign` | `gcloud storage sign-url` |

`sign-url`은 서비스 계정으로만 서명해요. 서비스 계정은 사람이 아니라 프로그램에 주는 신분이에요. 8강에서 다뤄요.

### 3. 데이터베이스 옮기기

[compose.db.yaml](./project/compose.db.yaml)은 카페 API와 데이터베이스 두 대를 켜요. `local-db`가 지금 쓰는 것, `cloud-db`가 클라우드에서 새로 빌린 것이라고 쳐요. `cloud-db`는 비어 있어요.

```bash
docker compose -f compose.db.yaml up -d --wait
docker compose -f compose.db.yaml exec -T local-db psql -q -U postgres -d shop_demo -c "INSERT INTO menus (name, price) VALUES ('쑥라떼', 5800)"
docker compose -f compose.db.yaml exec -T cloud-db psql -U postgres -d shop_demo -c '\dt'
```

```
Did not find any tables.
```

새 메뉴를 하나 넣어 뒀어요. 표와 데이터를 파일로 뽑아 새 데이터베이스에 넣어요.

```bash
docker compose -f compose.db.yaml exec -T local-db pg_dump -U postgres shop_demo > backup.sql
docker compose -f compose.db.yaml exec -T cloud-db psql -q -U postgres -d shop_demo < backup.sql > /dev/null
docker compose -f compose.db.yaml exec -T cloud-db psql -U postgres -d shop_demo -c 'SELECT count(*) FROM menus'
```

```
 count 
-------
     5
(1 row)
```

이제 앱에 주소만 바꿔 줘요. `DSN`의 `host`가 `DB_HOST` 값을 따라가요. 정말 옮겨 갔는지 옛 데이터베이스를 끄고 불러요.

```bash
DB_HOST=cloud-db docker compose -f compose.db.yaml up -d --wait
docker compose -f compose.db.yaml stop local-db
curl http://localhost:8000/menus
```

```
[{"id":1,"name":"아메리카노","price":4500,"soldOut":false},{"id":2,"name":"라떼","price":5000,"soldOut":true},{"id":3,"name":"모카","price":5500,"soldOut":false},{"id":4,"name":"녹차","price":4800,"soldOut":false},{"id":5,"name":"쑥라떼","price":5800,"soldOut":false}]
```

앱 코드와 이미지는 한 글자도 안 바꿨어요. RDS나 Cloud SQL로 옮길 때도 같은 순서예요. 다만 뽑은 뒤에 들어온 주문은 빠지니, 실제로는 앱을 잠깐 멈추거나 두 데이터베이스를 맞춰 주는 이전 도구를 써요.

### 4. 맡기면 무엇이 달라지나요

| 일 | 컨테이너로 직접 | RDS, Cloud SQL |
| --- | --- | --- |
| 백업 | 내가 해요 | 정해 두면 매일 해 줘요 |
| 보안 업데이트 | 내가 해요 | 정한 시간에 해 줘요 |
| 표 설계, 느린 쿼리 | 내가 해요 | **내가 해요** |
| 누가 접속하나 | 내가 정해요 | **내가 정해요** |

AWS 콘솔의 만들기 화면에는 Aurora가 먼저 골라져 있어요. RDS PostgreSQL을 쓰려면 엔진을 다시 골라요.

값은 켜 둔 시간만큼 나가요. 연습용으로 만들었다면 끝나고 지워요. RDS는 꺼 둬도 디스크 값이 나가고, 7일이 지나면 저절로 다시 켜져요. Cloud SQL도 꺼 둔 동안 디스크와 IP 값이 나가요.

**무엇을 고르나요?**

- 사진과 첨부 파일은 데이터베이스에 넣지 말고 객체 저장소에 두고, 표에는 파일 이름만 적어요.
- 표가 서로 이어지면 PostgreSQL부터 골라요. AWS와 GCP 어느 쪽으로도 옮기기 쉬워요. DynamoDB와 Firestore는 상대 쪽에 같은 것이 없어서 옮기려면 앱을 고쳐야 해요.
- 앱과 데이터베이스는 같은 회사, 같은 리전에 둬요. 떨어뜨리면 느리고 밖으로 나가는 전송 요금도 붙어요.

### 5. 같은 일을 에이전트에게

포스터를 올리고 주소를 만드는 일을 맡겨요. 규칙은 [project/CLAUDE.md](./project/CLAUDE.md)에 적었어요. 1절에서 지운 버킷을 다시 만들고 시작해요.

```bash
aws s3 mb s3://club-files
claude -p "poster.txt를 photos/poster.txt로 올리고, 10분 동안만 열리는 주소를 만들어 주세요." \
  --model qwen3-4b-32k --tools Bash --allowedTools "Bash(aws s3 *)" \
  --output-format stream-json --verbose | uv run show_run.py
```

파일 이름만 `photo.txt`로 바꿔 돌린 결과예요. 세 번 모두 올리고 주소까지 만들었어요. 긴 주소와 키 번호는 `…`로 줄였어요.

```
[시작] 쓸 수 있는 도구 1개
[도구] Bash {"command": "aws s3 cp photo.txt s3://club-files/photos/photo.txt"}
[도구] Bash {"command": "aws s3 presign s3://club-files/photos/photo.txt --expires-in 600"}
[결과] Completed 16 Bytes/16 Bytes (1.8 KiB/s) with 1 file(s) remaining
upload: ./photo.txt to s3://club-files/photos/photo.txt
[결과] http://127.0.0.1:5055/club-files/photos/photo.txt?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=…
[답] 파일 `photo.txt`를 `s3://club-files/photos/photo.txt`에 성공적으로 업로드했습니다.
10분 동안만 열리는 주소는 다음과 같습니다:
**http://127.0.0.1:5055/club-files/photos/photo.txt?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=…&X-Amz-Expires=600&…**
이 주소는 10분 후에 만료됩니다.
[기록] 주고받기 3번, 입력 합계 6,881토큰
```

사람이 확인할 것은 두 가지예요. 파일이 정말 올라갔는지, 주소의 기한이 부탁한 10분인지예요.

```bash
aws s3 ls s3://club-files --recursive
```

주소에서 `X-Amz-Expires=600`을 찾아요. `aws s3 *`를 열어 주면 지우기까지 할 수 있어요. 8강에서 못 지우는 키로 바꿔요.

다 했으면 모두 지워요.

```bash
docker compose down
docker compose -f compose.db.yaml down
rm backup.sql
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `aws s3 cp 파일 s3://버킷/이름` | S3에 올려요 |
| `gcloud storage cp 파일 gs://버킷/이름` | Cloud Storage에 올려요 |
| `aws s3 presign s3://버킷/이름 --expires-in 초` | 기한이 있는 주소를 만들어요 |
| `pg_dump -U 사용자 데이터베이스 > 파일` | 표와 데이터를 파일로 뽑아요 |
| `psql -U 사용자 -d 데이터베이스 < 파일` | 뽑은 파일을 새 데이터베이스에 넣어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `BucketNotEmpty` | 버킷에 파일이 남았어요 | 파일을 먼저 지워요 |
| `BucketAlreadyExists` | 다른 사람이 쓰는 버킷 이름이에요 | 동아리 이름과 날짜를 붙여 다른 이름을 써요 |
| 주소를 불렀는데 `403` | 공개되지 않은 파일이거나 기한이 지났어요 | `presign`으로 새 주소를 만들어요 |
| `relation "menus" does not exist` | 새 데이터베이스에 표를 안 넣었어요 | `backup.sql`을 넣어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```bash
bash tools/demo.sh
bash tools/demo_db.sh
```

- `demo.sh`가 1·2절, `demo_db.sh`가 3절의 출력을 `tools/out/198-NN.txt`에 다시 받아요. 두 개 모두 1분 안에 끝나요. `demo_db.sh`는 `cafe-api` 이미지가 없으면 5강 `project/`로 만들어 쓰고 지워요.
- 2026-12-28에 AWS CLI 2.44.8, Google Cloud SDK 594.0.0, Moto 5.2.7 개발판, `fsouza/fake-gcs-server`와 `postgres:18`의 그날 latest로 받았어요.
- 흉내 서버가 진짜와 다른 점: Moto는 기한이 지난 presigned URL도 열어 줘요. fake-gcs-server에서는 `gcloud storage rm`이 오류를 내서 지우기는 넣지 않았어요. 버킷 이름이 전 세계에서 하나뿐인 것도 흉내 내지 않아요.
- 5절의 출력은 `photo.txt`로 시험한 세 번 가운데 세 번째이고 `tools/out/198-agent.txt`에, 세 번 모두의 기록은 `198-agent-runs.txt`에 있어요. 덱은 `python3 tools/gen.py slides`로 만들어요.
- 문서로 확인한 곳(2026-12-28): [presigned URL의 기한](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html), [새 버킷의 공개 차단](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html), [sign-url](https://docs.cloud.google.com/sdk/gcloud/reference/storage/sign-url), [RDS 멈추기](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html), [Cloud SQL 멈추기](https://docs.cloud.google.com/sql/docs/mysql/start-stop-restart-instance)
- 문제 해결 표의 `BucketAlreadyExists`와 `relation … does not exist`는 재현하지 않은 표준 문구예요.
- 덱의 콘솔 화면은 2026-12-28과 12-30에 강사 계정에서 찍었어요. 12-30 화면은 자원을 켜서 찍고 바로 지웠어요. 계정 번호와 프로젝트 ID는 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요. RDS와 Cloud SQL의 크기·백업·공개 접속 칸은 없어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 6강 · 컨테이너로 배포하기](../197-cloud-deploy) · [커리큘럼](../README.md) · [다음: AWS와 GCP 8강 · 권한과 비밀 값 →](../199-cloud-iam-secrets)

<!-- /curriculum:nav -->

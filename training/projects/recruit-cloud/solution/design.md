# 동아리 모집 신청 서비스 설계 (예시)

## 1. 무슨 일을 맡기나요

| 하는 일 | AWS | GCP |
| --- | --- | --- |
| 신청 API를 컨테이너로 켜기 | ECS Express Mode | Cloud Run |
| 포스터와 첨부 파일 보관 | S3 | Cloud Storage |
| 신청자 명단 PostgreSQL | RDS | Cloud SQL |
| 데이터베이스 비밀번호 | Secrets Manager | Secret Manager |
| 모집 질문에 답하는 모델 | Bedrock | Gemini platform |
| 에이전트가 도는 자리 | AgentCore Runtime | Agent runtime |

에이전트는 질문 하나에 답 하나로 끝나서, 신청 API와 같은 컨테이너에 두기로 했어요.

## 2. 한 달 견적

- AWS 합계: $97.64
- GCP 합계: $33.65
- 값을 가장 크게 가른 줄: 늘 켜 두는 컨테이너와 로드 밸런서
- 견적에서 빠진 것: 인터넷으로 내보내는 데이터, 로그, 무료 제공

## 3. 고른 쪽과 까닭

GCP를 골랐어요. 3월 두 주를 빼면 손님이 거의 없어서, 요청이 없을 때 0대로 줄어드는 쪽이 맞아요. 신청이 일 년 내내 이어지거나 학교가 AWS를 쓴다면 AWS로 바꿔요.

## 4. 요금 사고 막기

- 한도 또는 알림: Cloud Run에 지출 상한을 걸고, 상한이 안 걸리는 Cloud SQL은 예산 알림을 걸어요.
- 끝나는 날과 지울 사람: 모집이 끝난 주 금요일, 운영진 한 명이 명단을 백업하고 프로젝트를 지워요.

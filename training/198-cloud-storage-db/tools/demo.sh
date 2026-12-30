#!/usr/bin/env bash
# 7강의 파일 저장소 명령을 흉내 S3와 흉내 Cloud Storage에 실제로 보내고 출력을 남겨요. 사용법: bash tools/demo.sh
. "$(dirname "$0")/../../tools/cloud_lab.sh"
docker compose up -d >/dev/null 2>&1; wait_url http://localhost:5055/; wait_url "http://localhost:4443/storage/v1/b?project=x"
run 'aws configure set aws_access_key_id test --profile lab; aws configure set aws_secret_access_key test --profile lab; aws configure set region ap-northeast-2 --profile lab; aws configure set endpoint_url http://localhost:5055 --profile lab'
LABENV="AWS_PROFILE=lab"
rec 198-01 "aws s3 mb s3://club-files" "aws s3 cp poster.txt s3://club-files/photos/poster.txt --no-progress" "aws s3 ls s3://club-files --recursive"
rec 198-02 "curl -s -o /dev/null -w '%{http_code}\n' http://localhost:5055/club-files/photos/poster.txt"
rec 198-03 "aws s3 presign s3://club-files/photos/poster.txt --expires-in 600"
rec 198-04 "curl -s \"\$(aws s3 presign s3://club-files/photos/poster.txt --expires-in 600)\""
rec 198-05 "aws s3 rb s3://club-files" "aws s3 rm s3://club-files/photos/poster.txt" "aws s3 rb s3://club-files"
LABENV="CLOUDSDK_CORE_PROJECT=club-demo CLOUDSDK_AUTH_DISABLE_CREDENTIALS=true CLOUDSDK_API_ENDPOINT_OVERRIDES_STORAGE=http://localhost:14443/"
rec 198-06 "gcloud storage buckets create gs://club-files --location=asia-northeast3"
rec 198-07 "gcloud storage cp poster.txt gs://club-files/photos/poster.txt"
rec 198-08 "gcloud storage ls gs://club-files/photos/" "gcloud storage cat gs://club-files/photos/poster.txt"
LABENV=""
rec 198-99 "aws --version" "gcloud --version | head -1"

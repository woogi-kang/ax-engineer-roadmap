#!/usr/bin/env bash
# 8강의 명령을 권한 검사를 켠 흉내 AWS에 실제로 보내고 출력을 남겨요. 사용법: bash tools/demo.sh
. "$(dirname "$0")/../../tools/cloud_lab.sh"
sed -i.bak "s/localhost:5055/localhost:15055/" setup.sh && rm setup.sh.bak
docker compose up -d >/dev/null 2>&1; wait_url http://localhost:5055/
rec 199-01 "bash setup.sh"
LABENV="AWS_PROFILE=kim"
rec 199-02 "aws sts get-caller-identity --query Arn --output text"
rec 199-03 "aws iam create-user --user-name club-agent --query User.Arn --output text" "aws iam put-user-policy --user-name club-agent --policy-name read-club-files --policy-document file://agent-policy.json"
K=$(run "aws iam create-access-key --user-name club-agent --query 'AccessKey.[AccessKeyId,SecretAccessKey]' --output text")
set -- $K; AK=$1
run "aws configure set aws_access_key_id $1 --profile agent; aws configure set aws_secret_access_key $2 --profile agent; aws configure set region ap-northeast-2 --profile agent; aws configure set endpoint_url http://localhost:15055 --profile agent"
LABENV="AWS_PROFILE=agent"
rec 199-04 "aws sts get-caller-identity --query Arn --output text" "aws s3 ls s3://club-files" "aws s3 cp s3://club-files/2027-form.csv -"
rec 199-05 "aws s3 rm s3://club-files/2027-form.csv" "aws s3 ls s3://club-private" "aws iam list-users"
LABENV="AWS_PROFILE=kim"
rec 199-06 "aws secretsmanager create-secret --name club/db-password --secret-string cafe1234 --query Name --output text" "aws secretsmanager get-secret-value --secret-id club/db-password --query SecretString --output text"
LABENV="AWS_PROFILE=agent"
rec 199-07 "aws secretsmanager get-secret-value --secret-id club/db-password"
LABENV="AWS_PROFILE=kim"
run "aws iam create-user --user-name club-app >/dev/null; aws iam put-user-policy --user-name club-app --policy-name p --policy-document file://app-policy.json"
K=$(run "aws iam create-access-key --user-name club-app --query 'AccessKey.[AccessKeyId,SecretAccessKey]' --output text"); set -- $K
run "aws configure set aws_access_key_id $1 --profile app; aws configure set aws_secret_access_key $2 --profile app; aws configure set region ap-northeast-2 --profile app; aws configure set endpoint_url http://localhost:15055 --profile app"
LABENV="AWS_PROFILE=app"
rec 199-08 "aws secretsmanager get-secret-value --secret-id club/db-password --query SecretString --output text" "aws s3 ls s3://club-files"
LABENV="AWS_PROFILE=kim"
rec 199-09 "aws iam delete-access-key --user-name club-agent --access-key-id $AK" "aws iam list-access-keys --user-name club-agent --query 'AccessKeyMetadata[].Status' --output text"
LABENV="AWS_PROFILE=agent"
rec 199-10 "aws s3 ls s3://club-files"
LABENV=""
rec 199-99 "aws --version"

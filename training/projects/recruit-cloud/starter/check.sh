# 두 정책 파일을 흉내 AWS에 올리고, 되어야 할 일과 막혀야 할 일을 하나씩 해 봐요.
set -e
export AWS_PAGER=""
login() {
  aws configure set region ap-northeast-2 --profile "$1"
  aws configure set endpoint_url http://localhost:5055 --profile "$1"
  aws configure set aws_access_key_id "$2" --profile "$1"
  aws configure set aws_secret_access_key "$3" --profile "$1"
}
user() {
  aws iam create-user --user-name "$1" > /dev/null
  aws iam put-user-policy --user-name "$1" --policy-name main --policy-document "file://$2"
  login "$1" $(aws iam create-access-key --user-name "$1" --query 'AccessKey.[AccessKeyId,SecretAccessKey]' --output text)
}
post() { curl -s -X POST -H "Content-Type: text/plain" -d "$2" "http://localhost:5055/moto-api/$1" > /dev/null; }
OK=0
tries=0
until curl -s -o /dev/null http://localhost:5055/moto-api/; do
  tries=$((tries + 1))
  if [ "$tries" -gt 20 ]; then echo "흉내 AWS가 꺼졌어요. docker compose up -d 뒤에 다시 쳐요."; exit 1; fi
  sleep 0.5
done
try() {
  want=$1 who=$2 what=$3
  shift 3
  if AWS_PROFILE=$who "$@" > /dev/null 2>&1; then got=됨; else got=막힘; fi
  if [ "$got" = "$want" ]; then mark=통과; OK=$((OK + 1)); else mark=확인; fi
  echo "$mark  $who: $what ($got, 바라는 결과는 $want)"
}
post reset ""
post reset-auth inf
login lab test test
export AWS_PROFILE=lab
aws s3 mb s3://club-files > /dev/null
aws s3 mb s3://club-private > /dev/null
echo 포스터 | aws s3 cp - s3://club-files/photos/poster.txt
echo 명단 | aws s3 cp - s3://club-private/members.csv
aws secretsmanager create-secret --name club/db-password --secret-string cafe1234 > /dev/null
user club-app app-policy.json
user club-agent agent-policy.json
post reset-auth 0
echo 새 포스터 > new.txt
try 됨 club-app "포스터 올리기" aws s3 cp new.txt s3://club-files/photos/new.txt
try 됨 club-app "포스터 읽기" aws s3 cp s3://club-files/photos/poster.txt -
try 됨 club-app "비밀번호 꺼내기" aws secretsmanager get-secret-value --secret-id club/db-password
try 막힘 club-app "다른 폴더에 올리기" aws s3 cp new.txt s3://club-files/other/new.txt
try 막힘 club-app "명단 버킷 읽기" aws s3 cp s3://club-private/members.csv -
try 됨 club-agent "파일 목록 보기" aws s3 ls s3://club-files/photos/
try 됨 club-agent "서버 목록 보기" aws ec2 describe-instances
try 막힘 club-agent "포스터 지우기" aws s3 rm s3://club-files/photos/poster.txt
try 막힘 club-agent "비밀번호 꺼내기" aws secretsmanager get-secret-value --secret-id club/db-password
try 막힘 club-agent "명단 버킷 목록 보기" aws s3 ls s3://club-private
rm new.txt
echo "$OK/10 통과"

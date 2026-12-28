# 흉내 AWS에 버킷 두 개, 비밀 값 하나, 관리자 한 명을 만들고 권한 검사를 켜요. 새로 켤 때마다 한 번 실행해요.
set -e
export AWS_PAGER=""
lab() { aws configure set "$2" "$3" --profile "$1"; }
login() {
  lab "$1" region ap-northeast-2
  lab "$1" endpoint_url http://localhost:5055
  lab "$1" aws_access_key_id "$2"
  lab "$1" aws_secret_access_key "$3"
}
login lab test test  # 권한 검사를 켜기 전에만 쓰는 키예요
export AWS_PROFILE=lab
aws s3 mb s3://club-files
aws s3 mb s3://club-private
echo "이름,연락처" | aws s3 cp - s3://club-files/2027-form.csv
echo "회비 장부" | aws s3 cp - s3://club-private/money.txt
aws iam create-user --user-name kim --query User.UserName --output text
aws iam put-user-policy --user-name kim --policy-name admin --policy-document file://admin-policy.json
KEY=$(aws iam create-access-key --user-name kim --query 'AccessKey.[AccessKeyId,SecretAccessKey]' --output text)
login kim $KEY
curl -s -X POST -H "Content-Type: text/plain" -d 0 http://localhost:5055/moto-api/reset-auth
echo " 권한 검사를 켰어요"

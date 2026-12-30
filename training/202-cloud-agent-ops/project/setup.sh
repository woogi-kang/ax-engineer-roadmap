# 흉내 AWS에 쓰는 자원과 안 쓰는 자원을 섞어 만들고, 관리자 kim과 읽기만 하는 agent의 키를 프로필에 넣어요.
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
  login "$3" $(aws iam create-access-key --user-name "$1" --query 'AccessKey.[AccessKeyId,SecretAccessKey]' --output text)
}
new() {
  aws ec2 run-instances --image-id "$AMI" --instance-type t3.micro \
    --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$1}]" --query "Instances[0].InstanceId" --output text
}
login lab test test
export AWS_PROFILE=lab
AMI=$(aws ec2 describe-images --owners amazon --filters "Name=name,Values=al2023-ami-2023*x86_64" --query "Images[0].ImageId" --output text)
WEB=$(new club-web)
OLD=$(new old-test)
aws ec2 stop-instances --instance-ids "$OLD" > /dev/null
aws ec2 create-volume --availability-zone ap-northeast-2a --size 50 --volume-type gp3 > /dev/null
IP=$(aws ec2 allocate-address --query AllocationId --output text)
aws ec2 associate-address --instance-id "$WEB" --allocation-id "$IP" > /dev/null
aws ec2 allocate-address > /dev/null
user kim admin-policy.json kim
user club-agent readonly-policy.json agent
curl -s -X POST -H "Content-Type: text/plain" -d 0 http://localhost:5055/moto-api/reset-auth > /dev/null
echo "준비됐어요. 관리자는 kim, 에이전트는 agent 프로필이에요."

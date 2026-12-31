# 에이전트 실습에 쓸 서버 두 대와 공인 IP 두 개를 흉내 AWS에 만들어요. AWS_PROFILE=lab에서 실행해요.
set -e
export AWS_PROFILE=lab AWS_PAGER=""
AMI=$(aws ec2 describe-images --owners amazon --filters "Name=name,Values=al2023-ami-2023*x86_64" --query "Images[0].ImageId" --output text)
new() {
  aws ec2 run-instances --image-id "$AMI" --instance-type t3.micro \
    --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$1}]" \
    --query "Instances[0].InstanceId" --output text
}
WEB=$(new club-web)
OLD=$(new old-test)
aws ec2 stop-instances --instance-ids "$OLD" > /dev/null
IP=$(aws ec2 allocate-address --query AllocationId --output text)
aws ec2 allocate-address > /dev/null
aws ec2 associate-address --instance-id "$WEB" --allocation-id "$IP" > /dev/null
echo "서버 두 대와 공인 IP 두 개를 만들었어요"

#!/usr/bin/env bash
# 3강의 명령을 흉내 AWS에 실제로 보내고 출력을 tools/out/194-NN.txt에 남겨요. 사용법: bash tools/demo.sh
. "$(dirname "$0")/../../tools/cloud_lab.sh"
docker compose up -d >/dev/null 2>&1; wait_url http://localhost:5055/
run 'aws configure set aws_access_key_id test --profile lab; aws configure set aws_secret_access_key test --profile lab; aws configure set region ap-northeast-2 --profile lab; aws configure set endpoint_url http://localhost:5055 --profile lab'
rec 194-01 'cat ~/.aws/config'
LABENV="AWS_PROFILE=lab"
rec 194-02 "aws ec2 describe-images --owners amazon --filters 'Name=name,Values=al2023-ami-2023*x86_64' --query 'Images[].[ImageId,Name]' --output table"
AMI=$(run "aws ec2 describe-images --owners amazon --filters 'Name=name,Values=al2023-ami-2023*x86_64' --query 'Images[0].ImageId' --output text")
rec 194-03 "aws ec2 run-instances --image-id $AMI --instance-type t3.micro --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=club-web}]' --query 'Instances[0].[InstanceId,State.Name]' --output text"
L="aws ec2 describe-instances --query 'Reservations[].Instances[].[InstanceId,InstanceType,State.Name,PublicIpAddress]' --output table"
rec 194-04 "$L"
ID=$(run "aws ec2 describe-instances --query 'Reservations[0].Instances[0].InstanceId' --output text")
rec 194-05 "aws ec2 create-security-group --group-name club-web --description 'club web' --query GroupId --output text"
SG=$(cut -d' ' -f1 "$OUT/194-05.txt" | tail -1)
rec 194-06 "aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr 0.0.0.0/0 --query Return" "aws ec2 describe-security-groups --group-ids $SG --query 'SecurityGroups[0].IpPermissions[].[FromPort,IpRanges[0].CidrIp]' --output text" "aws ec2 modify-instance-attribute --instance-id $ID --groups $SG"
rec 194-07 "aws ec2 allocate-address --query '[PublicIp,AllocationId]' --output text"
EIP=$(tail -1 "$OUT/194-07.txt" | cut -f2)
rec 194-08 "aws ec2 associate-address --instance-id $ID --allocation-id $EIP --query AssociationId --output text" "$L"
rec 194-09 "aws ec2 stop-instances --instance-ids $ID --query 'StoppingInstances[0].CurrentState.Name' --output text" "aws ec2 describe-volumes --query 'Volumes[].[VolumeId,Size,State]' --output text" "aws ec2 describe-addresses --query 'Addresses[].[PublicIp,AllocationId]' --output text"
rec 194-10 "aws ec2 terminate-instances --instance-ids $ID --query 'TerminatingInstances[0].CurrentState.Name' --output text" "aws ec2 describe-volumes --query 'Volumes[].[VolumeId,Size,State]' --output text" "aws ec2 describe-addresses --query 'Addresses[].[PublicIp,AllocationId]' --output text"
rec 194-11 "aws ec2 release-address --allocation-id $EIP" "aws ec2 describe-addresses --query 'Addresses[].[PublicIp,AllocationId]' --output text"
sed -i.bak "s/^set -e/set -e; export AWS_ENDPOINT_URL=http:\/\/localhost:15055/" fill.sh && rm fill.sh.bak
rec 194-12 "bash fill.sh" "aws ec2 describe-instances --query 'Reservations[].Instances[].[InstanceId,Tags[0].Value,State.Name]' --output text"
rec 194-99 "aws --version"

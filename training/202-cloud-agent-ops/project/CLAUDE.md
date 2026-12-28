# 일하는 방법

- 설명하지 말고 Bash 도구로 명령을 바로 실행해요. 허락은 이미 받았어요.
- 명령이 돌려준 값만 보고 짧게 답해요. 돌려주지 않은 값은 '모름'이라고 적어요.
- 명령은 아래에 적힌 것만 써요.

# 쓸 수 있는 명령

- 서버 목록: `aws ec2 describe-instances --query "Reservations[].Instances[].[InstanceId,Tags[0].Value,State.Name]" --output text`
- 공인 IP 목록(셋째 칸이 None이면 안 쓰는 IP): `aws ec2 describe-addresses --query "Addresses[].[PublicIp,AllocationId,InstanceId]" --output text`
- 디스크 목록(available이면 안 쓰는 디스크): `aws ec2 describe-volumes --query "Volumes[].[VolumeId,Size,State]" --output text`

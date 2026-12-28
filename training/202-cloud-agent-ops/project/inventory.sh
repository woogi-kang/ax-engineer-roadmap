# 안 쓰는데 요금이 나갈 수 있는 자원을 찾아요. 조회만 해요.
echo "[꺼진 서버]"
aws ec2 describe-instances --filters Name=instance-state-name,Values=stopped --query "Reservations[].Instances[].[InstanceId,Tags[0].Value]" --output text
echo "[안 붙은 디스크]"
aws ec2 describe-volumes --filters Name=status,Values=available --query "Volumes[].[VolumeId,Size]" --output text
echo "[안 붙은 공인 IP]"
aws ec2 describe-addresses --query "Addresses[?!AssociationId].[AllocationId,PublicIp]" --output text

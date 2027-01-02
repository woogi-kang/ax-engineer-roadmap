#!/usr/bin/env bash
# 11강의 명령을 흉내 AWS에 실제로 보내고 출력을 남겨요. 사용법: bash tools/demo.sh
. "$(dirname "$0")/../../tools/cloud_lab.sh"
sed -i.bak "s/localhost:5055/localhost:15055/" setup.sh && rm setup.sh.bak
docker compose up -d >/dev/null 2>&1; wait_url http://localhost:5055/
rec 202-01 "bash setup.sh"
LABENV="AWS_PROFILE=agent"
rec 202-02 "bash inventory.sh"
VOL=$(grep -o 'vol-[0-9a-f]*' "$OUT/202-02.txt" | head -1); OLD=$(grep -oE '\bi-[0-9a-f]{17}' "$OUT/202-02.txt" | head -1); EIP=$(grep -o 'eipalloc-[0-9a-f]*' "$OUT/202-02.txt" | head -1)
rec 202-03 "aws ec2 delete-volume --volume-id $VOL" "aws ec2 release-address --allocation-id $EIP"
LABENV="AWS_PROFILE=kim"
rec 202-04 "aws ec2 delete-volume --volume-id $VOL" "aws ec2 release-address --allocation-id $EIP" "aws ec2 terminate-instances --instance-ids $OLD --query 'TerminatingInstances[0].CurrentState.Name' --output text"
rec 202-05 "bash inventory.sh"

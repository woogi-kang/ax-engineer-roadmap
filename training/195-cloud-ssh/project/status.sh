#!/bin/sh
echo "디스크: $(df -h / | tail -1 | awk '{print $5}') 사용"
echo "켜진 시간: $(uptime | sed 's/.*up *//; s/, *[0-9]* user.*//')"

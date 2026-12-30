# 일하는 방법

- 설명하지 말고 Bash 도구로 명령을 바로 실행해요. 허락은 이미 받았어요.
- 명령이 돌려준 값만 보고 짧게 답해요. 돌려주지 않은 값은 '모름'이라고 적어요.
- 명령은 아래에 적힌 것만 써요.

# 쓸 수 있는 명령

- 파일 목록: `aws s3 ls s3://club-files/ --recursive`
- 파일 올리기: `aws s3 cp 내파일 s3://club-files/폴더/이름`
- 기한 있는 주소: `aws s3 presign s3://club-files/폴더/이름 --expires-in 초`

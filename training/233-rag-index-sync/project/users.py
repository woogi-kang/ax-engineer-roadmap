# 13강(로그인과 권한)의 get_user()가 토큰을 확인한 뒤 데이터베이스에서 찾아 오는 값이에요.
# 이 강의에는 로그인 서버가 없어서 이름으로 찾게 했어요.
USERS = {
    "haneul": {"name": "haneul", "role": "고객"},
    "sori": {"name": "sori", "role": "상담팀"},
    "boss": {"name": "boss", "role": "관리자"},
}

# 역할마다 볼 수 있는 공개 범위
SCOPES = {
    "고객": ["고객"],
    "상담팀": ["고객", "상담팀"],
    "관리자": ["고객", "상담팀", "관리자"],
}


def get_user(name: str) -> dict:
    return USERS[name]

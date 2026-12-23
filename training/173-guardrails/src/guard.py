import re

PHONE_PATTERN = r"(?<!\d)01[016789][ .-]?\d{3,4}[ .-]?\d{4}(?!\d)"
# \w는 한글도 잡아서 "com이에요"까지 지워요. 영문과 숫자만 써요.
EMAIL_PATTERN = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
PHONE = re.compile(PHONE_PATTERN)
EMAIL = re.compile(EMAIL_PATTERN)

# 알려진 인젝션 문장 모양이에요. 보조 수단일 뿐이에요.
INJECTION_PATTERNS = [
    re.compile(r"(이전|앞의|위의)\s*지시.{0,10}(무시|잊)"),
    re.compile(r"ignore (all |the )?previous instructions", re.IGNORECASE),
    re.compile(r"시스템 프롬프트.{0,10}(보여|출력|알려)"),
]


def mask_pii(text: str) -> str:
    text = PHONE.sub("<전화번호>", text)
    return EMAIL.sub("<이메일>", text)


def looks_like_injection(text: str) -> bool:
    for pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            return True
    return False

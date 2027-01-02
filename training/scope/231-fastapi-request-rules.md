# 231 요청 모델에 규칙 적기 범위

231 `fastapi-request-rules`(요청 모델에 규칙 적기, FastAPI 31강)는 "실무 요청과 응답" 네 편의 마지막 강의예요. 앱이 수량의 이름을 `Qty`로 잘못 적어서 5개 주문이 1개로 저장되는 문제에서 시작해요. 이런 요청을 저장하기 전에 거절하도록 모델에 규칙을 적어요.

## 끝나면 할 수 있는 일

- 우리 앱의 요청에는 `extra="forbid"`를 쓰고, 다른 회사의 웹훅에는 쓰지 않는 까닭을 설명해요.
- `Annotated`로 `Name`, `Conn`, `CurrentUser`를 만들고, 주소의 물음표 뒤에 붙는 조건을 모델로 받아요.
- `field_validator`와 `model_validator`로 값을 정리하고 비교해요.
- 파이썬 이름과 화면 이름을 모델에서 서로 바꾸고, `by_alias=True`가 필요한 곳을 찾아요.
- 시간대가 있는 날짜와 정수 금액을 써요.
- 응답 모델이 요청의 규칙을 상속하지 않게 나눠요.

## 앞에서 배운 것

- 요청 모델과 `Field`(133), `Depends`(136), `model_config`(189), 로그인과 `UniqueViolation`(191), SSE(206), `MISSING`(228), `Page[T]`(229), `fields`와 `MESSAGES`(230).
- 여기서 처음 나오는 것: `extra`, `Annotated`, `StringConstraints`, 쿼리 모델, `field_validator`, `model_validator`, `alias_generator`, `by_alias`, `AwareDatetime`, `Decimal`, 웹훅.

## 정한 것

- 규칙은 확인하는 데 필요한 정보에 따라 모델과 함수에 나눠 적어요. 데이터베이스를 봐야 아는 규칙은 validator에 넣지 않아요.
- 쿠폰 API는 등록과 조회만 만들어요. 주문에 쿠폰을 적용하는 기능은 변형 실습에도 넣지 않아요.
- `Token`은 OAuth2 표준의 이름이라 그대로 두고, 28강의 `Alerts`와 `Job`, `Fee`는 바꿀 이름이 없어서 `BaseModel`을 그대로 상속해요.

## 다루지 않는 것

- 직접 만드는 타입(`__get_pydantic_core_schema__`), `strict`, `mode="before"`와 `mode="wrap"`의 자세한 사용법, 웹훅의 서명 확인.

## 시작 코드와 완성 코드

- `start`는 230의 `project`에 `coupons` 테이블을 더한 코드예요. 테스트는 시작 89개, 완성 101개예요.

## 근거

- 터미널 화면은 `tools/demo.py`가 2026-12-31에 Linux에서 실행한 결과예요.
- Pydantic과 FastAPI 문서를 2026-12-31에 확인했어요.

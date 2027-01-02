# 191 로그인과 권한 범위

191 `fastapi-auth`(로그인과 권한, FastAPI 13강)는 누구나 `DELETE /products/4`를 보낼 수 있는 쇼핑몰 API에 로그인을 추가해요. 상품은 관리자만 바꾸고, 고객은 로그인한 뒤 자기 주문만 조회해요. 12강 끝의 `~/shop-api`를 이어 써요. 로그인의 원리(서명, 401과 403)는 Next.js 20강(177)에서 배웠지만, 듣지 않은 수강생도 따라올 수 있게 처음부터 다시 설명해요.

## 끝나면 할 수 있는 일

- 비밀번호를 Argon2 해시로 저장하고, 로그인할 때 비교해요.
- 로그인한 사용자에게 30분짜리 JWT를 발급하고, 요청의 `Authorization: Bearer` 헤더에서 읽어 확인해요.
- `Depends(get_user)`와 `Depends(get_admin)`으로 상황에 맞게 401과 403을 보내요.
- 주문에 사용자 번호를 저장하고 `WHERE user_id = %s`로 자기 주문만 조회해요.
- 로그인을 추가한 뒤 실패한 테스트를 고치고, 거절해야 하는 요청을 테스트로 적어요.

## 앞에서 배운 것

- `.env`와 `BaseSettings`(189), fixture와 `TestClient`(190), `Depends`(136), 고유 값과 `REFERENCES`(SQL 2강), `except`로 DB 오류 잡기(136), 401·403·서명된 토큰(177).
- 여기서 처음 나오는 것: `pwdlib`의 `PasswordHash`, `pyjwt`의 `encode`와 `decode`, `OAuth2PasswordBearer`, `OAuth2PasswordRequestForm`, 다른 의존성을 쓰는 의존성, `dependencies=[Depends(...)]`, `datetime`과 `timedelta`, `openssl rand -hex 32`.

## 다루는 것

- 순서: 로그인 없이 상품 삭제하기, 비밀번호를 그대로 저장한 결과, 해시, 토큰 발급, 토큰으로 사용자 찾기, 관리자와 고객의 권한 나누기.
- JWT의 내용은 누구나 읽을 수 있다는 것(비밀 값을 넣지 않아요). 고치면 서명이 맞지 않아 401을 받아요.
- 이름이 틀려도 비밀번호가 틀려도 같은 응답을 보내고, 없는 이름일 때도 해시를 한 번 비교하는 이유.
- `/docs`의 Authorize 버튼, `curl`로 토큰 받아 보내기. 로그인 요청만 JSON이 아니라 폼이라 JSON으로 보내면 422인 것.
- 관리자는 psql의 `UPDATE users SET is_admin = true`로 정해요. 가입 API로는 관리자가 될 수 없어요.
- `users` 테이블과 `orders.user_id`를 추가한 새 `shop.sql`을 실행하면 앞에서 만든 상품과 주문이 지워진다는 안내.
- 9강의 my-shop 주문 버튼은 토큰을 보내지 않아 401을 받는다는 것. 화면의 로그인은 다루지 않는다고 밝혀요.

## 다루지 않는 것

- 토큰을 브라우저 어디에 둘지와 화면 로그인, 쿠키 세션(177), 리프레시 토큰, 로그아웃할 때 토큰을 무효로 만들기(30분 동안은 유효하다고 밝혀요), 로그인 시도 제한, 이메일 확인과 비밀번호 재설정, 소셜 로그인, OAuth2 scope, RBAC, HTTPS 설정. 운영하기 전에 더 필요한 기능으로 이름만 적어요.

## 다음 강의로 이어지는 코드

완성 코드는 `131-fastapi-first/tools/shop-api-steps/s191`이고 테스트는 23개예요.

## 근거

- 화면과 숫자는 `191-fastapi-auth/tools/demo.py`가 2026-12-23에 FastAPI 0.168.3, pwdlib 0.4.2, PyJWT 2.15.1, pytest 9.2.0, PostgreSQL 18.6에서 실행한 결과예요. 전체 화면은 `tools/out/res.json`에 있어요. Windows에서는 실행하지 않았어요.
- 코드 구조는 [FastAPI 공식 문서의 OAuth2와 JWT](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)를 따랐어요. 없는 이름에도 해시를 비교하는 방법도 여기에 있어요.
- Argon2id의 최소값(메모리 19MiB, 2번 반복)은 [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), 2단계 인증이 없을 때 15자보다 짧으면 약하다는 기준은 [OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), 토큰을 서버에서 끊기 어렵다는 한계는 [OWASP JSON Web Token](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html)에서 확인했어요(2026-12-23).
- 로그인 요청을 한꺼번에 보내면 메모리가 모자랄 수 있다는 말은 설정값(한 번에 64MiB)으로 계산한 설명이고, 서버가 멈출 때까지 시험하지는 않았어요.

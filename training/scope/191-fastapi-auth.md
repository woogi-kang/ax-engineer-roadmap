# 191 로그인과 권한 범위

191 `fastapi-auth`(로그인과 권한, FastAPI 13강)는 누구나 `DELETE /products/4`를 보낼 수 있는 쇼핑몰 API에 로그인을 붙여요. 상품은 관리자만 고치고, 주문은 로그인한 고객이 자기 것만 봐요. 12강 끝의 `~/shop-api`를 이어 써요. 로그인의 원리(서명, 401과 403)는 Next.js 20강(177)에서 배웠지만, 건너뛴 수강생도 따라올 수 있게 한 줄씩 다시 적어요.

## 끝나면 할 수 있는 일

- 비밀번호를 Argon2 해시로 저장하고, 로그인할 때 비교해요.
- 로그인한 고객에게 30분짜리 JWT를 주고, 요청의 `Authorization: Bearer`에서 읽어 확인해요.
- `Depends(get_user)`와 `Depends(get_admin)`으로 401과 403을 나눠 막아요.
- 주문에 고객 번호를 저장하고 `WHERE user_id = %s`로 자기 것만 돌려줘요.
- 로그인을 붙여 깨진 테스트를 읽고 고치며, 막혀야 할 요청을 테스트로 남겨요.

## 앞에서 배운 것

- `.env`와 `BaseSettings`(189), fixture와 `TestClient`(190), `Depends`(136), 고유 값과 `REFERENCES`(SQL 2강), `except`로 DB 오류 잡기(136), 401·403·서명된 토큰(177).
- 여기서 처음 나오는 것: `pwdlib`의 `PasswordHash`, `pyjwt`의 `encode`와 `decode`, `OAuth2PasswordBearer`, `OAuth2PasswordRequestForm`, 다른 의존성을 부르는 의존성, `dependencies=[Depends(...)]`, `datetime`과 `timedelta`, `openssl rand -hex 32`.

## 다루는 것

- 막히는 순서대로: 아무나 상품을 지우는 장면, 비밀번호를 그대로 저장하면 보이는 것, 해시, 토큰 만들기, 토큰으로 고객 찾기, 관리자만, 내 주문만.
- JWT의 가운데 칸은 누구나 읽을 수 있다는 것(비밀 값을 넣지 않아요). 고치면 서명이 맞지 않아 401이에요.
- 이름이 틀려도 비밀번호가 틀려도 같은 답을 주고, 없는 이름에도 해시를 한 번 비교하는 까닭.
- `/docs`의 Authorize 버튼, `curl`로 토큰 받아 보내기. 로그인 요청만 JSON이 아니라 폼이라 JSON으로 보내면 422인 것.
- 관리자는 psql의 `UPDATE users SET is_admin = true`로 정해요. 가입 API로는 관리자가 될 수 없어요.
- `shop.sql`이 `users` 표와 `orders.user_id`를 더한 새 파일로 바뀌어서, 다시 넣으면 앞에서 만든 상품과 주문이 지워진다는 안내.
- 9강의 my-shop 주문 버튼은 토큰을 보내지 않아 401이 된다는 것. 화면의 로그인은 다루지 않는다고 밝혀요.

## 다루지 않는 것

- 토큰을 브라우저 어디에 둘지와 화면 로그인, 쿠키 세션(177), 리프레시 토큰, 로그아웃으로 토큰 무효로 만들기(30분 동안은 통한다고 밝혀요), 로그인 시도 제한, 이메일 확인과 비밀번호 재설정, 소셜 로그인, OAuth2 scope, RBAC, HTTPS 설정. 운영에 쓰려면 더 필요한 것으로 이름만 적어요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s191`이고 테스트는 23개예요.

## 근거

- 화면과 숫자는 `191-fastapi-auth/tools/demo.py`가 2026-12-23에 FastAPI 0.168.3, pwdlib 0.4.2, PyJWT 2.15.1, pytest 9.2.0, PostgreSQL 18.6에서 실행한 결과예요. 전체 화면은 `tools/out/res.json`에 있어요. Windows에서는 실행하지 않았어요.
- 코드의 짜임은 [FastAPI 공식 문서의 OAuth2와 JWT](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)를 따랐어요. 없는 이름에도 해시를 비교하는 방법도 여기에 있어요.
- Argon2id의 최소값(메모리 19MiB, 2번 반복)은 [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), 2단계 인증이 없을 때 15자보다 짧으면 약하다는 기준은 [OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), 토큰을 서버에서 끊기 어렵다는 한계는 [OWASP JSON Web Token](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html)에서 확인했어요(2026-12-23).
- 로그인 요청을 한꺼번에 보내면 메모리가 모자랄 수 있다는 말은 설정값(한 번에 64MiB)으로 계산한 설명이고, 서버를 무너뜨려 보지는 않았어요.

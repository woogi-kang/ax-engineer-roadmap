# 130 HTTP와 REST 기초 범위

이 강의부터 분류가 백엔드예요. 92와 99에서 `fetch`로 받기만 하던 상품을 예로, 클라이언트와 서버가 HTTP로 주고받는 요청과 응답을 읽어요. 서버는 수강생이 만들지 않아요. 챕터 폴더의 연습 서버 `shop_server.py`(파이썬 표준 라이브러리만 사용, 8000번, 상품 넷과 주문)를 `curl -O`로 받아 `uv run shop_server.py`로 실행해요. 3쪽은 92의 `http.server`에 POST를 보내 `501 Unsupported method ('POST')`를 받는 장면이에요. 강의 글의 실무 상황은 화면에서 보낸 주문에 `Content-Type`이 빠져 415가 온 일이에요. 색은 모든 장에서 클라이언트 파랑, 서버 초록, 요청 주황, 응답 청록, 헤더 보라, 본문 자주, 오류 빨강이에요.

다루는 것
- `curl 주소`, `-i`(상태 줄과 헤더), `-v`(`>` 보낸 줄과 `<` 받은 줄), 요청과 응답의 네 부분(시작 줄, 헤더, 빈 줄, 본문), 주소의 다섯 부분(scheme, host, port, path, query)
- 메서드 GET POST PUT PATCH DELETE와 `-X`, `-H "Content-Type: application/json"`, `-d`, POST의 `201 Created`와 `Location`, DELETE의 `204 No Content`(본문 없음), PUT(전체 수정)과 PATCH(일부 수정), 43의 SQL과 비교
- 상태 코드 다섯 종류와 200 201 204 400 404 405(`Allow`) 415 500, 4xx는 요청을 고치고 5xx는 서버를 확인하기
- `Content-Type`과 헤더, 쿼리 `?maxPrice=5000`(zsh에서는 주소를 큰따옴표로 감싸기), 72의 JSON
- 대상 이름(복수 명사)과 메서드로 주소를 정하는 REST(`/getProducts`처럼 동사를 적은 주소와 비교), API 명세 표
- 92와 99의 `fetch`로 같은 요청 보내기(`method`, `headers`, `body: JSON.stringify(...)`, `res.status`, `res.ok`)
- 오류: 작은따옴표나 끝 쉼표가 있는 JSON의 400, `Content-Type`을 빠뜨린 415, 없는 번호의 404와 `res.ok`, 서버에 연결하지 못한 `Failed to connect`와 `TypeError: fetch failed`, 잘못 적은 주소와 메서드의 404와 405
- 실제 상황: 주문 세 건 처리하기, 같은 POST를 두 번 보내 주문이 두 건 생기는 것, 회원 API 설계, 일곱 가지 상황에 맞게 200 201 204 400 404 405 415 고르기

다루지 않는 것: 서버 코드 읽기와 만들기(FastAPI 강의), HTTPS와 인증서, 쿠키와 세션, 인증 헤더, CORS 자세히(FastAPI 강의), 캐시 헤더, HTTP/2와 HTTP/3, 웹소켓, GraphQL.

터미널 출력은 130의 `tools/demo.py`로 실제 curl 8.5.0, Python 3.15.3, uv 0.14.0, zsh 5.9, Node.js v26.15.1을 `/Users/haneul`에서 실행해 옮기고, 터미널과 편집기 창은 그림으로 그려요.

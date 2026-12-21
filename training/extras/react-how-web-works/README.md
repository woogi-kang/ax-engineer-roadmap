# 번외 · 웹은 어떻게 동작하는가

> 정규 챕터에 들어가지 않는 번외 자료예요. 주소를 치고 Enter를 누르면 화면이 뜨기까지 무슨 일이 있는지 바닥부터 봐요. 브라우저와 서버가 글자로 된 요청과 응답을 주고받고, 브라우저가 그 글자를 화면으로 그리고, JS가 그 화면을 바꾸는 원리예요. 끝에는 웹이 정적 사이트에서 서버 렌더링, SPA로 바뀐 까닭을 보며 React가 왜 나왔는지까지 이어 가요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 관련 챕터 | 번외 목록 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/extras/react-how-web-works/react-how-web-works-slides.html) · [PDF 받기](https://axroadmap.com/decks/extras/react-how-web-works/react-how-web-works-slides.pdf) | [HTML과 CSS 1강 · HTML 문서 구조](../../54-html-basics), [HTML과 CSS 7강 · CSS 기초: 글꼴과 색상](../../60-css-basics), [자바스크립트 8강 · DOM 조작](../../74-js-dom), [React 3강 · 프로젝트 구조 이해하기](../../82-react-structure), [React 13강 · 서버에서 데이터 불러오기](../../92-react-fetch) | [번외 목록](../README.md) |

<!-- /curriculum:top -->

따라 칠 실습 덱이 아니라 개념을 읽는 덱이에요. HTML과 CSS 1강(HTML), 7강(CSS), 자바스크립트 8강(DOM)을 봤다면 언제 봐도 되고, React 1강부터 14강까지 배우는 중이라면 더 잘 이어져요.

## 이런 분께 맞아요

- 브라우저 주소창에 Enter를 누르면 어디로 무엇이 가는지 그림이 안 그려져요.
- React 13강에서 `fetch`로 받은 응답, 200과 304, 404가 무엇인지 정확히 모르겠어요.
- DOM이 무엇인지, HTML과 화면 사이에 무슨 단계가 있는지 궁금해요.
- 정적 사이트, 서버 렌더링, SPA라는 말을 들었는데 차이를 모르겠어요.
- React가 왜 필요한지 웹의 흐름 안에서 알고 싶어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 질문에서 시작 | 3–4 | Enter를 누르고 0.06초 동안의 실제 시간, 이름으로 주소를 찾고 묻고 답을 받아 그리는 큰 그림 |
| 2. 요청과 응답 (HTTP) | 5–12 | URL의 여섯 부분, DNS(이름을 IP로), 클라이언트와 서버, `curl -v`로 본 요청 글자와 응답 글자, 상태 코드 200·304·404·500, 메서드와 기억하지 않는 서버, HTTP와 HTTPS |
| 3. 브라우저가 그리는 과정 | 13–18 | 주요 렌더링 경로, HTML에서 DOM, CSSOM과 렌더 트리(`display: none`), 레이아웃(실제 상자 값), 페인트와 합성, 파일을 받는 순서와 `script` 자리 |
| 4. JS가 화면을 바꾸는 원리 | 19–21 | DOM을 바꾸면 브라우저가 다시 그리기, 무엇을 바꾸느냐에 따라 다시 하는 단계, 화면 여러 곳을 손으로 맞추기의 어려움 |
| 5. 정적 사이트에서 SPA까지 | 22–27 | 1991년부터 2016년까지의 흐름, 정적 사이트, 서버 렌더링(요청마다 다른 HTML), SPA(빈 `#root`와 JS를 끈 화면), 세 방식 비교표, 벽에 부딪혀 바뀐 까닭 |
| 정리 | 28–29 | 개념 한 줄 정리, 용어 한 장 |

## 핵심 개념

### 요청과 응답은 글자예요

`curl -v`로 같은 요청을 보내면 브라우저가 화면 뒤에서 주고받는 글자가 보여요. 꺾쇠 `>` 줄이 보낸 요청, `<` 줄이 받은 응답이에요.

```
> GET / HTTP/1.1
> Host: localhost:8000
> User-Agent: curl/8.5.0
> Accept: */*
>
< HTTP/1.0 200 OK
< Content-type: text/html
< Content-Length: 464
<
<!doctype html>
…
```

첫 줄에 할 일(메서드, 경로)이나 결과(상태 코드)를 적고, 그 아래에 `이름: 값` 모양의 헤더, 빈 줄, 본문이 와요.

### 상태 코드

| 첫 숫자 | 뜻 | 예 |
| --- | --- | --- |
| 2 | 성공 | 200 OK |
| 3 | 다른 데를 봐요 | 304 Not Modified (갖고 있는 그대로 써요) |
| 4 | 요청한 쪽 잘못 | 404 (그런 경로가 없어요) |
| 5 | 서버 쪽 잘못 | 500 (서버 코드가 멈췄어요) |

### 브라우저가 화면을 그리는 다섯 단계

1. HTML을 읽어 DOM(태그의 나무)을 만들어요.
2. CSS를 읽어 CSSOM(규칙의 표)을 만들어요.
3. 둘을 합쳐 보일 것만 모은 렌더 트리를 만들어요. `display: none`, `head`, `script`는 빠져요.
4. 레이아웃: 상자마다 자리와 크기를 계산해요.
5. 페인트: 그 자리에 글자와 색을 픽셀로 칠해요. 여러 겹이면 마지막에 합성해요.

JS가 DOM을 바꾸면 브라우저가 이 단계를 필요한 만큼 다시 해요. 글자나 너비를 바꾸면 레이아웃부터, 색만 바꾸면 페인트부터, `transform`과 `opacity`는 합성만 다시 해요.

### 정적 사이트, 서버 렌더링, SPA

| | 정적 사이트 | 서버 렌더링 | SPA |
| --- | --- | --- | --- |
| HTML을 만드는 곳 | 미리 만든 파일 | 서버 · 요청마다 | 브라우저의 JS |
| 처음 받는 HTML | 내용이 다 있어요 | 내용이 다 있어요 | 거의 빈 껍데기 |
| 페이지 안에서 바꾸기 | 다른 파일로 이동 | 페이지 전체를 다시 | 데이터만 받아 일부만 |
| JS를 끄면 | 그대로 보여요 | 그대로 보여요 | 아무것도 안 보여요 |

요즘은 Next.js처럼 첫 화면은 서버에서 그려 보내고, 그 뒤는 브라우저의 React가 이어받아 섞어 써요.

## 직접 확인해 보기

따라 칠 필요는 없지만, React 13강의 파이썬 서버로 덱의 요청과 응답을 직접 볼 수 있어요. HTML과 CSS 1강의 HTML 파일이 있는 폴더에서 서버를 켜요.

```bash
uv run python -m http.server 8000
```

새 터미널을 열고 `curl`로 요청을 보내요(Windows는 Git Bash에서 쳐요).

```bash
curl -v http://localhost:8000/
```

```bash
curl -I http://localhost:8000/없는파일.html
```

브라우저에서는 F12의 Network 탭으로 같은 요청과 상태 코드를 볼 수 있어요. 서버는 `Ctrl+C`로 꺼요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `curl -v 주소` | 요청과 응답 글자를 모두 보여 줘요 |
| `curl -I 주소` | 본문 없이 상태 줄과 헤더만 받아요 |
| `uv run python -m http.server 8000` | 지금 폴더를 파일 그대로 주는 서버로 열어요 (React 13강) |

## 문제 해결

| 증상 | 까닭 | 이렇게 해요 |
| --- | --- | --- |
| 사이트에 연결할 수 없음, `ERR_NAME_NOT_RESOLVED` | DNS가 그 이름을 못 찾았어요 | 주소의 철자를 확인해요 |
| `ERR_CONNECTION_REFUSED` | 그 주소와 포트에 켜진 서버가 없어요 | 서버를 켰는지, 포트 번호가 맞는지 봐요 |
| `404` | 서버는 있지만 그 경로의 파일이 없어요 | 경로와 파일 이름을 확인해요 |
| `curl: command not found` | curl이 없어요 | Windows는 Git Bash에서 쳐요 |

## 강사용

- 덱은 번외 폴더에서 `python3 tools/demo.py`로 실제 출력을 모으고 `python3 tools/gen.py slides`로 장을 만들어요. 그다음 `node ../../tools/build_player.js slides react-how-web-works-slides.html`, `node ../../tools/export.js slides react-how-web-works-slides.pdf`예요.
- 터미널 줄은 curl 8.5.0, uv로 켠 Python 3.13 `http.server`, Node.js v26.14.0으로 실제로 친 출력이에요. curl은 터미널에서 친 것처럼 가상 터미널(`script`)로 실행했고, 이 컴퓨터의 프록시 안내 한 줄은 빼고 옮겼어요.
- 브라우저 화면, DOM 목록, 상자 값, 시간은 `tools/shoot.js`(Playwright Chromium)가 알려 준 실제 값이에요. SPA 화면은 React 14강의 `~/my-cafe` 개발 서버로 찍었어요.
- HTTPS, 화면 여러 곳을 손으로 맞추는 장면, 단계별 다시 그리기 표는 개념 그림이에요. 500은 이 파일 서버로 만들 수 없어 이름만 적었어요.
- 역사 연도: 첫 웹사이트 1991년 8월(CERN), PHP 1995년, Gmail 2004년 4월, 구글 지도 2005년 2월, Ajax라는 이름 2005년 2월(제시 제임스 개럿), React 공개 2013년 5월, Next.js 2016년 10월.

<!-- curriculum:nav -->

[커리큘럼](../../README.md) · [번외 목록](../README.md)

<!-- /curriculum:nav -->

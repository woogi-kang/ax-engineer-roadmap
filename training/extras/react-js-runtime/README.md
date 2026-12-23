# 번외 · JavaScript 런타임과 비동기의 원리

> 정규 챕터에 들어가지 않는 번외 자료예요. 자바스크립트 12강에서 규칙으로 배운 실행 순서와 React 14강에서 막혔던 catch 문제가 왜 생기는지, 콜 스택과 이벤트 루프와 두 줄의 대기열 그림으로 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 관련 챕터 | 번외 목록 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/extras/react-js-runtime/react-js-runtime-slides.html) · [PDF 받기](https://axroadmap.com/decks/extras/react-js-runtime/react-js-runtime-slides.pdf) | [자바스크립트 12강 · 동기와 비동기](../../78-js-async), [React 14강 · 로딩과 오류 상태 처리](../../93-react-loading-error) | [번외 목록](../README.md) |

<!-- /curriculum:top -->

예제 코드는 원리를 보여 줄 만큼만 짧게 쓰고, 그림과 시간표로 따라가요. 자바스크립트 12강(동기와 비동기)과 React 14강(로딩과 오류 상태 처리)을 마쳤다면 언제 봐도 돼요. 브라우저와 Node.js 모두에 해당하는 내용이고, React 앱도 이 위에서 돌아가요.

## 이런 분께 맞아요

- `setTimeout(..., 0)`이 왜 아래 줄보다 늦게 찍히는지 설명하지 못해요.
- `then`과 `setTimeout` 중 무엇이 먼저 찍힐지 헷갈려요.
- try로 감쌌는데 catch가 불리지 않고 `Uncaught (in promise)`가 남은 적이 있어요.
- 무거운 계산을 하는 동안 버튼이 눌리지 않는 까닭이 궁금해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 왜 필요한가 | 3–6 | 적은 순서와 다르게 찍히는 A D C B, 2초 동안 눌리지 않는 버튼, 불리지 않는 catch, 런타임 그림 한 장 |
| 2. 콜 스택 | 7–10 | 함수를 부르면 쌓이는 칸, 오류의 at 줄, throw가 catch를 찾아 내려가는 길, 스택을 붙잡는 반복문 |
| 3. 이벤트 루프와 태스크 큐 | 11–14 | 기다림을 맡는 브라우저와 Node, 태스크 큐와 이벤트 루프, 0ms 타이머, 화면 그리기 |
| 4. 마이크로태스크와 Promise | 15–19 | 두 번째 줄 마이크로태스크 큐, A D C B를 한 칸씩, then 사슬, Promise 상자, 두 줄 비교와 세 질문 |
| 5. async와 await가 하는 일 | 20–25 | await가 함수를 둘로 나누는 것, 스택을 떠났다 혼자 돌아오는 함수, 사라진 부른 곳, await 없이 부르면 못 잡는 try, 고치는 세 가지, useEffect와 async |
| 6. 함정과 실제 상황 | 26–28 | async를 붙여도 막히는 무거운 계산, 출력 순서 맞히기 연습, 카페 앱 다시 시도 버튼 한 번의 길 |
| 정리 | 29 | 질문마다 떠올릴 그림 |

## 핵심 개념

### 런타임 그림

| 부분 | 하는 일 |
| --- | --- |
| 콜 스택 | 엔진이 지금 실행하는 함수를 쌓아 둬요. 맨 위 한 칸만 실행해요 |
| 브라우저 · Node | 타이머, 네트워크, 화면 이벤트, 파일처럼 기다리는 일을 엔진 대신 맡아요 |
| 태스크 큐 | 다 된 타이머 콜백, 클릭, 응답 도착이 줄을 서요 |
| 마이크로태스크 큐 | `then` `catch` `finally`에 넘긴 함수와 `await` 다음 줄이 줄을 서요 |
| 이벤트 루프 | 스택이 비면 줄에서 함수를 꺼내 스택에 올려요 |

### 이벤트 루프 한 바퀴

1. 태스크 큐에서 하나를 꺼내 실행해요. 처음 실행하는 `main.js` 전체도 태스크 하나예요.
2. 스택이 비면 마이크로태스크 큐를 빌 때까지 전부 실행해요. 그사이 새로 선 것까지요.
3. 브라우저라면 필요할 때 화면을 그려요. 그리고 1로 돌아가요.

실제 브라우저는 클릭 줄, 타이머 줄처럼 태스크 큐를 여러 개 두고 골라 꺼내요. 여기서는 한 줄로 줄여서 봐요. 근거는 [HTML 표준의 이벤트 루프](https://html.spec.whatwg.org/multipage/webappapis.html#event-loops)예요(2026-12-23 확인).

### 실행 순서를 맞히는 세 질문

1. 지금 스택에서 도는 동기 코드는 어디까지인가요?
2. 그다음 마이크로태스크 큐에 선 것은요? (빌 때까지)
3. 그다음 태스크 큐 맨 앞은요? (하나만, 그리고 다시 2로)

### await와 try

`await`는 함수를 앞부분과 뒷부분으로 나눠요. 뒷부분은 기다리던 Promise가 다 되면 마이크로태스크로 혼자 스택에 올라와요. 그때 스택에는 처음 그 함수를 부른 곳이 없어요.

```javascript
try {
  loadMenus(); // 오류는 0.5초 뒤, try가 끝난 다음에 나요
} catch (error) {
  console.log("잡았어요:", error.message); // 불리지 않아요
}
```

async 함수는 안에서 난 오류를 부른 곳으로 던지지 않아요. 거부된(rejected) Promise에 담아 돌려줘요. `await` 없이 부르면 try는 그 Promise를 기다리지 않고 끝나요. 첫 `await`보다 먼저 `throw`해서 try가 아직 실행 중일 때도 마찬가지예요.

```javascript
async function loadMenus() {
  throw new Error("서버 응답 500"); // await 없이 바로 던져요
}

try {
  loadMenus();
  console.log("1. try 끝"); // 이 줄이 찍혀요
} catch (error) {
  console.log("잡았어요:", error.message); // 여기는 불리지 않아요
}
```

고치는 법은 세 가지예요.

| 방법 | 모양 | 되는 이유 |
| --- | --- | --- |
| try를 async 함수 안으로 | `try { await ... } catch { }` | 뒷부분이 try 안으로 돌아와서 그 try의 catch가 받아요 |
| 부르는 쪽에서 await | `try { await loadMenus(); } catch { }` | Promise가 거부되면 `await`가 그 자리에서 오류를 던져요. 부르는 쪽도 async 함수 안이어야 해요 |
| 돌려받은 Promise에 catch | `loadMenus().catch(...)` | Promise가 rejected가 되면 넘긴 함수를 마이크로태스크로 불러요 |

React 14강의 `MenuList`는 첫 번째 모양이에요. `useEffect`에 async 함수를 바로 넣지 않는 이유도 같은 그림에 있어요. async 함수는 늘 Promise를 돌려주는데, `useEffect`는 돌려받은 값을 정리 함수 자리로 써요.

## 실습

자바스크립트 1강의 `~/js-basics`에서 `main.js`를 바꿔 가며 `node main.js`로 실행해요. 출력을 보기 전에 세 질문으로 먼저 순서를 적어 보고 맞춰 봐요. 파일을 만들지 않고 해 보려면 학습 사이트의 "바로 쳐 보기" 칸에서 순서 바꾸기와 catch 고치기를 할 수 있어요.

1. 슬라이드 3쪽의 A D C B 코드를 `main.js`에 적고 실행해요.

    ```bash
    node main.js
    ```

2. 17쪽의 then 사슬 코드로 바꾸고, `then`을 하나 더 이어 붙인 뒤 다시 실행해요. 타이머는 여전히 맨 끝이에요.
3. 27쪽의 연습 코드를 적고, 실행하기 전에 다섯 줄이 어떤 순서로 찍힐지 종이에 먼저 적어 봐요. 그다음 실행해서 견줘요.
4. 5쪽의 try 밖 코드를 실행해서 `Error: 서버 응답 500`으로 멈추는 것을 봐요.
5. `await wait(500);` 줄을 지우고 다시 실행해요. 이번에는 try가 실행 중일 때 오류가 나는데도 `1. try 끝`이 찍히고 `Error: 서버 응답 500`으로 멈춰요. 봤으면 그 줄을 되살려요.
6. 24쪽의 세 가지 방법으로 하나씩 고쳐 `잡았어요: 서버 응답 500`이 찍히는지 봐요.

## 명령어 요약

| 하고 싶은 일 | 방법 |
| --- | --- |
| 파일 실행 | `node main.js` |
| 지금 코드 다음, 다음 태스크로 미루기 | `setTimeout(함수, 0)` |
| 지금 코드 바로 뒤로 미루기 | `Promise.resolve().then(함수)` |
| async 함수의 오류 받기 1 | 함수 안에서 `try { await ... } catch (error) { }` |
| async 함수의 오류 받기 2 | 부르는 쪽 async 함수에서 `try { await 함수(); } catch (error) { }` |
| async 함수의 오류 받기 3 | `함수().catch((error) => { })` |
| useEffect에서 async 쓰기 | 안에 `async function`을 만들고 바로 부르기 |

## 문제 해결

| 증상 | 해결 |
| --- | --- |
| try로 감쌌는데 `Uncaught (in promise)`가 남아요 | 함수 안에서 `await`를 try로 감싸거나, `await 함수()`로 부르거나, 돌려받은 Promise에 `.catch`를 붙여요 |
| `setTimeout(..., 0)`이 아래 줄보다 늦어요 | 정상이에요. 0은 지금 코드가 다 끝난 다음 태스크라는 뜻이에요 |
| 타이머 시간보다 늦게 불려요 | 스택을 붙잡은 코드가 끝나야 불려요. 적은 시간은 "그보다 빨리는 안 부른다"는 뜻이에요 |
| 계산하는 동안 버튼과 화면이 멈춰요 | async를 붙여도 계산은 같은 엔진이 해요. 계산을 나누거나 서버로 보내요 |
| ms 숫자가 슬라이드와 달라요 | 컴퓨터와 실행할 때마다 몇 ms씩 달라요. 순서는 같아요 |

## 강사용

- 터미널 출력은 `tools/run_node.js`로 `tools/samples/*.js`를 `/Users/haneul/js-basics/main.js` 자리에 두고 실제 Node.js v26.15.0에서 `node main.js`로 실행해 색까지 옮겼어요(`tools/out/node.json`). 시간이 찍히는 출력은 실행할 때마다 몇 ms씩 달라요. 오류 아래 Node 안쪽 `at` 줄은 첫 줄만 남겼어요. 나중에 더한 `throw-first.js`와 `await-caller.js`는 Node.js v26.14.0에서 실행하고, 출력에 찍힌 폴더 이름만 `/Users/haneul/js-basics`로 맞췄어요.
- 브라우저 장면(2초 동안 눌리지 않는 버튼, `Uncaught (in promise)`)은 `tools/demo.js`가 `tools/pages/`를 연습용 서버 `127.0.0.1:3000`에 띄우고 Playwright Chromium으로 실제로 눌러 잰 값(`tools/out/browser.json`)이에요. Console 칸 모양은 그림이에요.
- 시간표 그림(콜 스택, 대기열, 출력 칸)은 실행 순서를 설명하려고 그린 그림이에요. 칸 하나는 한 순간이고, 순서는 실제 출력과 맞춰 봤어요. 이벤트 루프 한 바퀴는 HTML 표준의 이벤트 루프 처리 모델을 줄인 그림이에요.
- 5파트의 await와 then 비교는 순서를 생각할 때 쓰는 바꿔 읽기예요. 엔진 안에서 똑같이 바뀌어 실행된다는 뜻은 아니라고 노트에 밝혔어요.
- 25쪽 useEffect의 tsc 메시지는 React 14강에서 실제로 받은 메시지를 옮겼어요.
- 다시 만들기: 번외 폴더에서 `node tools/run_node.js "$(which node)"`와 `node tools/demo.js`로 출력을 만들고, `python3 tools/gen.py slides`, `node ../../tools/build_player.js slides react-js-runtime-slides.html`, `node ../../tools/export.js slides react-js-runtime-slides.pdf`를 차례로 쳐요.

<!-- curriculum:nav -->

[커리큘럼](../../README.md) · [번외 목록](../README.md)

<!-- /curriculum:nav -->

# 번외 자료

정규 챕터와 따로 두는 보충 자료예요. 수업에서 자주 막히는 곳을 골라 만들어요. 순서가 없어서 필요한 것만 골라 봐요.

<!-- curriculum:extras -->

| 제&#8288;목 | 다루는 내용 | 슬&#8288;라&#8288;이&#8288;드 | P&#8288;D&#8288;F |
| --- | --- | --- | --- |
| [개발 환경 한 번에 준비하기](./dev-setup) | 첫 강의 전에 보는 준비 자료. 어느 강의 전에 무엇까지 깔면 되는지, 점검 스크립트 `check.sh`를 읽고 돌리기, Git과 VS Code, GitHub 첫 로그인, `~/.zshrc`와 nvm, JDK 25 | [열&#8288;기](https://axroadmap.com/decks/extras/dev-setup/dev-setup-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/dev-setup/dev-setup-slides.pdf) |
| [터미널 환경에 적응하기](./terminal-path-help) | 탐색기와 터미널 맞춰 보기(`cd ..` `cd -` `cd ~`), 위치에 따라 달라지는 명령, `-h`와 `--help`, origin과 main 이름의 관례, git과 uv 도움말 읽기 | [열&#8288;기](https://axroadmap.com/decks/extras/terminal-path-help/terminal-path-help-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/terminal-path-help/terminal-path-help-slides.pdf) |
| [AI 에이전트 하네스 만들기](./agent-harness) | Claude Code로 보는 규칙 파일(CLAUDE.md, AGENTS.md), 도구와 MCP, 권한과 훅, 검사, 스킬, 서브에이전트. 프롬프트, 컨텍스트, 루프, 그래프로 넓어진 AI 엔지니어링의 흐름 | [열&#8288;기](https://axroadmap.com/decks/extras/agent-harness/agent-harness-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/agent-harness/agent-harness-slides.pdf) |
| [AI로 서비스 로고 만들기](./ai-branding) | 디자이너 없이 팀 프로젝트 로고 만들기. 브리프 여섯 줄, 로고 종류와 네 가지 테스트, Claude Code와 로고 스킬로 흑백 시안 받기, 고칠 곳 말하기, 시안 열두 개 비교하기, 탭 아이콘과 공유 카드, 색과 글꼴을 Next.js에 넣기, 상표와 저작권 확인 | [열&#8288;기](https://axroadmap.com/decks/extras/ai-branding/ai-branding-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/ai-branding/ai-branding-slides.pdf) |
| [웹은 어떻게 동작하는가](./react-how-web-works) | 주소를 치고 Enter를 누르면 화면이 뜨기까지. URL과 DNS, 클라이언트와 서버, 글자로 된 요청과 응답, 상태 코드, DOM·CSSOM·렌더 트리·레이아웃·페인트, JS가 화면을 바꾸는 원리, 정적 사이트에서 서버 렌더링과 SPA로 바뀐 까닭 | [열&#8288;기](https://axroadmap.com/decks/extras/react-how-web-works/react-how-web-works-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/react-how-web-works/react-how-web-works-slides.pdf) |
| [왜 React인가](./react-why) | 명령형에서 선언형으로. DOM을 직접 고치던 방법의 한계, 화면 = f(state), 웹 화면을 바꾸는 방법의 역사(jQuery, 양방향 연결, 통째로 다시 그리기), 컴포넌트와 단방향 흐름, React가 대신 치르는 비용 | [열&#8288;기](https://axroadmap.com/decks/extras/react-why/react-why-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/react-why/react-why-slides.pdf) |
| [React는 내부에서 무엇을 하는가](./react-internals) | 버튼 한 번에 일어나는 계기, 렌더, 커밋, effect. 가상 DOM과 재조정, key의 원리, state 스냅샷과 batching, 훅이 순서에 의존하는 이유, effect는 바깥과 맞추는 일 | [열&#8288;기](https://axroadmap.com/decks/extras/react-internals/react-internals-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/react-internals/react-internals-slides.pdf) |
| [JavaScript 런타임과 비동기의 원리](./react-js-runtime) | 콜 스택, 기다림을 맡는 브라우저와 Node, 태스크 큐와 마이크로태스크 큐, 이벤트 루프 한 바퀴, Promise와 async/await가 하는 일, await 없이 부르면 밖의 try가 catch를 못 하는 이유 | [열&#8288;기](https://axroadmap.com/decks/extras/react-js-runtime/react-js-runtime-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/react-js-runtime/react-js-runtime-slides.pdf) |

<!-- /curriculum:extras -->

새 번외는 `extras/주제` 폴더에 만들고 맨 위 `curriculum.json`의 `extras`에 한 줄 더한 뒤 `python3 tools/build_readme.py`를 쳐요.

---

[커리큘럼](../README.md)

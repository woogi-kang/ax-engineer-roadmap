# 도구 호출과 MCP 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| 도구 호출 직접 짜기 (`training/153-tool-calling`) | 일부 | 0 | 2 | 0 | 보강 |
| MCP는 왜 생겼나 (`training/154-mcp-why`) | 전부 | 0 | 1 | 4 | 보강 |
| MCP 서버 만들기 (`training/155-mcp-server`) | 일부 | 0 | 1 | 2 | 보강 |
| 리소스, 프롬프트, HTTP 서버 (`training/156-mcp-resources-http`) | 전부 | 0 | 1 | 5 | 보강 |
| MCP 클라이언트와 보안 (`training/157-mcp-client-security`) | 일부 | 2 | 3 | 3 | 보강 |

## 도구 호출 직접 짜기

`training/153-tool-calling` · 판정 `보강` · 실행 확인 `일부`

실행 메모: schema.py 출력은 교안과 같았어요. one_step.py와 agent_loop.py는 Ollama가 없어 모델 호출을 못 했고(ConnectionError 확인), 가짜 ollama.chat을 끼워 루프, 도구 두 개, 없는 도구 안내, max_steps=1, 틀린 인자 TypeError를 확인했어요. 모델이 지은 답 글자는 확인하지 못했어요.

공통 문제 표시: R2, R4, R5

### 큼 · 153-2 · `training/153-tool-calling/README.md:47`

- 원문: `질문 ──▶ 모델 ──(tool_calls: get_price, {"menu": "라떼"})──▶ 내 코드가 get_price("라떼") 실행`
- 문제: 이 강의의 중심은 모델과 내 코드가 번갈아 움직이고, 그때마다 messages가 한 줄씩 늘어나는 과정이에요. 그런데 해설은 글자 그림 한 장이고, 4쪽은 화살표가 차례로 나오는 완성 그림, 13쪽은 다 끝난 뒤의 메시지 네 줄 표예요. 지금 누구 차례인지, 어느 순간에 어떤 메시지가 붙는지, 두 번째로 물을 때 모델이 무엇을 받는지 넘겨 볼 수 없어요. 도구를 두 개 부를 때나 max_steps에 닿을 때 리스트가 어떻게 달라지는지도 끝난 출력으로만 봐요.
- 근거(화면): README 46~51줄, 4쪽(slides/big.html), 12쪽(slides/loop_code.html), 13쪽(slides/conv.html) 화면을 열어 봤어요. 앞뒤로 넘기거나 값을 바꾸는 조작은 없어요. 가짜 ollama.chat을 끼워 run()을 돌리니 모델이 첫 번째에는 메시지 1개(user), 두 번째에는 3개(user, assistant, tool)를 받았어요. 모델 없이도 장면을 만들 수 있어요.
- 고칠 방법: 88강에서 만들 장면 도구를 그대로 써요. 왼쪽에 messages 리스트, 오른쪽에 모델과 내 코드의 차례를 두고 한 칸씩 넘기게 해요. 질문 네 개(도구 1개, 2개, 0개)와 max_steps를 고르게 하고, 넘기기 전에 다음에 붙을 메시지의 role을 먼저 고르게 해요.
- 작업 크기: 대

### 큼 · 153-1 · `training/153-tool-calling/README.md:57`

- 원문: `## 실습`
- 문제: 강의를 끝까지 따라 해도 스스로 확인할 문제가 없고, 브라우저에서 바꿔 볼 실습 칸도 없어요. 예상을 묻는 곳은 '직접 해 보기'(tools/experiment.json) 한 문제뿐이고 보기도 둘이에요. 학습 목표를 이뤘는지 수강생이 알 방법이 없어요.
- 근거(원문대조): training/153-tool-calling 폴더에 quiz.json과 practice.json이 둘 다 없어요(2026-12-22 폴더 목록 확인). 예상 문제는 tools/experiment.json 하나예요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. 모델은 못 돌리니 가짜 응답 리스트를 주는 실습 칸으로 루프를 짜게 해요(Pyodide). 문제 후보: 첫 응답의 content가 왜 비어 있나, role: tool 메시지를 빼면 다음 차례에 무슨 일이 생기나, max_steps=1이면 어디서 멈추나.
- 작업 크기: 중

## MCP는 왜 생겼나

`training/154-mcp-why` · 판정 `보강` · 실행 확인 `전부`

실행 메모: client.py, spy.py, 빠진 봉투와 _meta 없는 요청, 옛 initialize, FastMCP 불러오기 오류, 서버 print() 오류를 mcp 2.4.0으로 모두 실행했어요. 모델 호출은 없는 강의예요.

공통 문제 표시: R2, R4, R5

### 큼 · 154-1 · `training/154-mcp-why/README.md:66`

- 원문: `## 실습`
- 문제: 강의를 끝까지 따라 해도 스스로 확인할 문제가 없고, 브라우저에서 바꿔 볼 실습 칸도 없어요. 예상을 묻는 곳은 '직접 해 보기'(tools/experiment.json) 한 문제뿐이고 보기도 둘이에요. 학습 목표를 이뤘는지 수강생이 알 방법이 없어요.
- 근거(원문대조): training/154-mcp-why 폴더에 quiz.json과 practice.json이 둘 다 없어요(2026-12-22 폴더 목록 확인). 예상 문제는 tools/experiment.json 하나예요.
- 고칠 방법: 파트마다 2~3문제를 넣고, 실제로 오간 여섯 줄을 요청과 답으로 짝짓는 재생형 실습을 만들어요. 문제 후보: 앱 4개와 도구 5개면 연결이 몇 개에서 몇 개로 주나, 리소스는 누가 고르나, _meta를 뺐을 때와 clientCapabilities만 뺐을 때 오류가 왜 다른가.
- 작업 크기: 중

### 작음 · 154-3 · `training/154-mcp-why/README.md:151`

- 원문: `echo '{"jsonrpc":"2.0","id":1,"method":"tools/call"`
- 문제: 빠진 열쇠를 알려 주는 오류를 본 수강생은 그 열쇠를 채워 다시 보내 보기 쉬워요. 그런데 clientCapabilities를 채워 같은 방법으로 보내면 아무것도 안 찍히고 끝나요. 틀린 요청에는 답이 오고 맞는 요청에는 답이 없으니 자기가 잘못했다고 생각해요.
- 근거(실행): "io.modelcontextprotocol/clientCapabilities":{}를 더한 tools/call을 echo … | uv run server.py로 네 번 보냈더니 모두 출력 없이 종료 코드 0이었어요. (echo …; sleep 5) | uv run server.py로 입력을 열어 두면 '라떼은(는) 4500원이에요.'가 와요. echo가 끝나 입력이 닫히면 서버가 도구 답을 쓰기 전에 꺼지는 것으로 보여요(까닭은 추론이에요).
- 고칠 방법: 오류를 본 다음 '이번엔 채워서 보내 보기'를 한 단계로 넣고, 명령을 (echo '…'; sleep 2) | uv run server.py로 적어요. 입력이 닫히면 stdio 서버도 꺼진다는 한 문장을 붙여요.
- 작업 크기: 소

### 작음 · 154-2 · `training/154-mcp-why/slides/no_caps.html:3`

- 원문: `요청마다 봉투가 다 있어야 서버가 받아 줘요`
- 문제: 19쪽은 protocolVersion, clientInfo, clientCapabilities 세 줄을 표로 보여 주면서 다 있어야 서버가 받아 준다고 해요. clientInfo는 빠져도 서버가 받아요. 하나씩 빼 보는 수강생은 clientInfo를 뺐을 때 오류가 안 나서 헷갈려요.
- 근거(실행): protocolVersion과 clientCapabilities만 넣은 tools/list를 server.py에 보내니 도구 목록이 정상으로 왔어요(mcp 2.4.0). 명세 2026-07-28 basic의 _meta 표도 clientInfo의 Required 칸이 No이고, 넣는 것이 SHOULD예요. https://modelcontextprotocol.io/specification/2026-07-28/basic (확인 2026-12-22)
- 고칠 방법: 제목을 '판 번호와 할 수 있는 일은 꼭 있어야 서버가 받아 줘요'로 바꾸고, 표의 clientInfo 줄에 '없어도 받지만 넣기를 권해요'를 더해요.
- 작업 크기: 소

### 작음 · 154-4 · `training/154-mcp-why/tools/experiment.json:4`

- 원문: `Client는 도구를 부르기 전에 서버가 무엇을 주는지 묻고 도구 목록을 받아요.`
- 문제: Client가 알아서 목록을 먼저 받는 것처럼 적었어요. 여섯 줄이 그 순서인 것은 spy.py가 list_tools()를 직접 부르고 나서 call_tool()을 불러서예요. 목록을 안 부르는 클라이언트를 짜서 엿보면 순서가 달라요. 오가는 순서도 여섯 줄 원문과 한 쌍씩 자른 화면(14~17쪽)으로만 보여 줘서, 누가 먼저 말하는지 한눈에 들어오지 않아요.
- 근거(실행): call_tool()만 부르는 클라이언트를 tee로 감싸 돌리니 server/discover → tools/call → tools/list 순서였어요(mcp 2.4.0). 목록은 결과 모양을 검사하려고 SDK가 나중에 받았어요.
- 고칠 방법: 까닭 문장을 'spy.py가 도구 목록을 받은 뒤 도구를 불러서 세 쌍이에요'로 고쳐요. 153에서 만들 장면 도구로 클라이언트와 서버 사이를 한 줄씩 넘겨 보게 하면 좋아요.
- 작업 크기: 소

### 작음 · 154-5 · `training/curriculum.json:420`

- 원문: `` `ClientSession` `initialize` `tools/list` `tools/call` ``
- 문제: 이 강의는 Client와 server/discover를 가르치고 initialize는 옛 방식이라고 해요. 그런데 사이트 검색에 쓰는 명령 목록에는 옛 이름 ClientSession과 initialize가 남아 있어요. server/discover로 찾으면 명령 목록에서 이 강의가 안 걸려요.
- 근거(원문대조): curriculum.json 420줄과 README 138, 168, 178줄을 대조했어요. commands는 site/lib/search.ts와 catalog.ts가 검색 글로 써요.
- 고칠 방법: commands를 `MCPServer("cafe")` `@mcp.tool()` `Client(...)` `server/discover` `tools/list` `tools/call`로 바꾸고 build_readme.py를 돌려요.
- 작업 크기: 소

## MCP 서버 만들기

`training/155-mcp-server` · 판정 `보강` · 실행 확인 `일부`

실행 메모: test_client.py, Inspector CLI 네 장면, 상대 경로 장면, claude mcp add, list, remove, --scope project를 실행했어요(설정은 작업 폴더로 돌렸어요). Claude Code에게 주문을 시키는 231줄은 모델 호출이라 미실행이에요. Inspector의 브라우저 화면도 열지 않았어요.

공통 문제 표시: R2, R4, R5

### 큼 · 155-1 · `training/155-mcp-server/README.md:61`

- 원문: `## 실습`
- 문제: 강의를 끝까지 따라 해도 스스로 확인할 문제가 없고, 브라우저에서 바꿔 볼 실습 칸도 없어요. 예상을 묻는 곳은 '직접 해 보기'(tools/experiment.json) 한 문제뿐이고 보기도 둘이에요. 학습 목표를 이뤘는지 수강생이 알 방법이 없어요.
- 근거(원문대조): training/155-mcp-server 폴더에 quiz.json과 practice.json이 둘 다 없어요(2026-12-22 폴더 목록 확인). 예상 문제는 tools/experiment.json 하나예요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. Literal과 Field를 바꾸면 스키마의 enum, minimum, maximum이 어떻게 달라지는지 Pydantic으로 바로 보는 실습 칸을 만들어요. 문제 후보: qty=21이면 함수 몸통이 실행되나, ToolError와 return의 차이, 쓰기 도구는 어느 것인가.
- 작업 크기: 중

### 작음 · 155-3 · `training/155-mcp-server/README.md:27`

- 원문: `` | 파일 읽고 쓰기, `pathlib`, `json` | FastAPI 1강 | ``
- 문제: 준비할 것 표가 pathlib을 FastAPI 1강에서 배웠다고 하지만 그 강의는 pathlib을 다루지 않아요. 복사한 cafe_server.py에는 Path(__file__).resolve().parent와 read_text()가 나오는데, 되짚어 볼 강의가 없어요. __file__의 뜻은 20쪽 노트에만 짧게 나와요.
- 근거(원문대조): 129-python-errors-files/README.md 346줄이 '다루지 않은 것'에 pathlib을 적었어요. 정규 강의 README에서 파이썬 pathlib을 설명하는 곳을 찾지 못했어요(글자 검색).
- 고칠 방법: 표에서 pathlib을 빼고, 2번 실습에 load_orders()와 save_orders() 네 줄을 보여 주면서 Path와 __file__을 한 줄씩 설명해요.
- 작업 크기: 소

### 작음 · 155-2 · `training/155-mcp-server/README.md:152`

- 원문: `"text": "{\"order_id\":\"A1\",\"menu\":\"레몬 에이드\"`
- 문제: 바로 앞에서 test_client.py를 돌려 A1(라떼 2잔)을 저장했으니, 이어서 Inspector로 주문하면 A2가 나와요. 교안에는 A1이라고 적혀 있어요. 까닭(저장된 주문 수 + 1)은 11쪽과 '직접 해 보기'에 있지만 해설에는 없어서, 해설만 따라 하는 수강생은 자기 화면이 틀린 줄 알아요.
- 근거(실행): README 순서대로 uv run test_client.py 다음에 npx -y @modelcontextprotocol/inspector --cli … place_order 레몬 에이드 3잔을 실행하니 order_id가 A2였어요(mcp 2.4.0, Inspector 2.20.0). 152줄과 156줄이 같이 어긋나요.
- 고칠 방법: 출력을 A2로 다시 받고, 'test_client.py가 A1을 저장해 둬서 A2예요'를 한 줄 붙여요. 처음부터 하려면 orders.json을 지우라고도 적어요.
- 작업 크기: 소

## 리소스, 프롬프트, HTTP 서버

`training/156-mcp-resources-http` · 판정 `보강` · 실행 확인 `전부`

실행 메모: HTTP 서버 두 대를 5470, 5471로 켜서 http_client.py, two_servers.py, curl 200과 400, /mcp 빠뜨리기, 포트 겹침, 서버 끄기, 없는 리소스, 필수 인자 빠짐, tone, 변수에 둔 주문을 모두 실행했어요. host=0.0.0.0은 밖에 여는 일이라 켜지 않았어요.

공통 문제 표시: R2, R4, R5, R6

### 큼 · 156-1 · `training/156-mcp-resources-http/README.md:58`

- 원문: `## 실습`
- 문제: 강의를 끝까지 따라 해도 스스로 확인할 문제가 없고, 브라우저에서 바꿔 볼 실습 칸도 없어요. 예상을 묻는 곳은 '직접 해 보기'(tools/experiment.json) 한 문제뿐이고 보기도 둘이에요. 학습 목표를 이뤘는지 수강생이 알 방법이 없어요.
- 근거(원문대조): training/156-mcp-resources-http 폴더에 quiz.json과 practice.json이 둘 다 없어요(2026-12-22 폴더 목록 확인). 예상 문제는 tools/experiment.json 하나예요.
- 고칠 방법: 파트마다 2~3문제를 넣어요. 실습 칸은 카페 기능 여섯 개를 도구, 리소스, 프롬프트로 나누는 문제와, 주문을 변수에 둘 때와 파일에 둘 때 서버 두 대의 결과를 맞히는 재생형이 맞아요.
- 작업 크기: 중

### 작음 · 156-6 · `training/156-mcp-resources-http/README.md:55`

- 원문: `**Streamable HTTP**는 MCP 메시지를 HTTP POST로 주고받는 방식이에요.`
- 문제: 인터넷 예제에는 sse로 여는 옛 서버가 아직 많고 SDK 2.4.0에도 mcp.run('sse')가 남아 있어요. 2강이 옛 FastMCP를 짚어 준 것과 달리, HTTP를 여는 이 강의는 HTTP+SSE가 지원 중단된 방식이라는 말을 하지 않아요. 수강생이 둘 중 무엇을 고를지 몰라요.
- 근거(공식문서): 명세의 지원 중단 목록에 HTTP+SSE transport가 있고 갈아탈 곳은 Streamable HTTP예요. https://modelcontextprotocol.io/specification/2026-07-28/deprecated (확인 2026-12-22). SDK 2.4.0 MCPServer.run()의 transport는 stdio, sse, streamable-http 셋이에요. scope 문서에도 SSE를 뺀다는 말은 없어요.
- 고칠 방법: 55줄 끝에 '옛 예제의 sse 방식은 지원 중단이라 새로 만들 때는 쓰지 않아요'를 한 문장 더해요.
- 작업 크기: 소

### 작음 · 156-2 · `training/156-mcp-resources-http/README.md:176`

- 원문: `8000번 서버에서 주문: {'order_id': 'A1', 'menu': '레몬 에이드'`
- 문제: 바로 앞 http_client.py가 A1(라떼 2잔)을 저장했으니 two_servers.py는 A2를 찍어요. 3강의 orders.json이 남은 프로젝트 폴더라면 143줄의 orders://A1도 더 큰 번호로 나와요. 교안은 둘 다 A1이에요.
- 근거(실행): README 순서대로 http_client.py 다음에 two_servers.py를 실행하니 두 줄 모두 order_id가 A2였어요(포트만 5470, 5471로 바꿨어요).
- 고칠 방법: 출력을 순서대로 다시 받고, 번호는 저장된 주문 수에 따라 다르다고 한 줄 적어요.
- 작업 크기: 소

### 작음 · 156-4 · `training/156-mcp-resources-http/README.md:180`

- 원문: `31강 nginx의 리버스`
- 문제: 31은 폴더 번호예요. 사이트에서는 'Docker와 데이터베이스 3강'으로 보여서 31강을 찾을 수 없어요.
- 근거(원문대조): 156 README 180줄과 curriculum.json의 과목 순서(29, 30, 31 → 3강)를 대조했어요. 같은 README 27줄은 'Docker와 데이터베이스 3강'이라고 맞게 적었어요.
- 고칠 방법: 'Docker와 데이터베이스 3강의 리버스 프록시'로 바꿔요.
- 작업 크기: 소

### 작음 · 156-5 · `training/156-mcp-resources-http/README.md:235`

- 원문: `[Errno 98] error while attempting to bind on address`
- 문제: 맥에서는 [Errno 48]로 나와요. 문제 해결 표와 22, 26쪽이 모두 리눅스 번호라, 맥 수강생이 오류 번호로 찾으면 안 걸려요.
- 근거(실행): macOS에서 같은 포트로 서버를 하나 더 켜니 ERROR: [Errno 48] error while attempting to bind on address ('127.0.0.1', 5470): address already in use가 나왔어요.
- 고칠 방법: '번호는 맥 48, 리눅스 98'이라고 더하고 address already in use를 찾을 말로 앞세워요.
- 작업 크기: 소

### 작음 · 156-3 · `training/156-mcp-resources-http/README.md:236`

- 원문: `` 서버를 안 켰거나 주소 끝 `/mcp`를 빠뜨렸어요 ``
- 문제: /mcp를 빠뜨리면 이 오류가 아니라 MCPError: Not Found가 나와요. 같은 강의 23쪽과 26쪽은 맞게 적었어요. 해설의 표로 찾는 수강생은 Not Found를 찾을 수 없고, ConnectError를 보고 멀쩡한 주소를 의심해요.
- 근거(실행): Client('http://127.0.0.1:5470')은 mcp.shared.exceptions.MCPError: Not Found, 서버를 끈 뒤에는 httpx2.ConnectError: All connection attempts failed였어요.
- 고칠 방법: ConnectError 줄에는 '서버를 안 켰거나 포트가 달라요'만 남기고, MCPError: Not Found 줄을 따로 더해요.
- 작업 크기: 소

## MCP 클라이언트와 보안

`training/157-mcp-client-security` · 판정 `보강` · 실행 확인 `일부`

실행 메모: cancel_client.py, spy_cancel.py, review_tools.py, 거절, 콜백 없음, ctx.elicit() 오류, requestState를 다른 서버로 보내기를 실행했어요. mcp_agent.py와 poisoned.py는 Ollama가 없어 가짜 ollama.chat으로 배선만 확인했고, 모델이 숨은 지시를 따르는지는 확인하지 못했어요. OAuth는 읽기만 하는 절이라 문서로만 봤어요.

공통 문제 표시: R2, R4, R5

### 심각 · 157-2 · `training/157-mcp-client-security/README.md:111`

- 원문: `uv run spy_cancel.py`
- 문제: 교안 순서대로 cancel_client.py 다음에 spy_cancel.py를 치면 이 강의의 핵심인 input_required 왕복 네 줄이 안 나와요. 'A1 주문이 없어요.' 오류 두 줄만 나와서 121~124줄의 설명을 따라갈 수 없어요. 취소하지 않은 다른 주문도 조용히 덮어써져요. 주문 번호를 '저장된 주문 수 + 1'로 지어서, A1을 지우고 A2만 남은 상태에서 새로 주문하면 다시 A2가 되기 때문이에요. 스크립트가 받은 번호 대신 A1을 적어 둔 것도 원인이에요. 바로 뒤 mcp_agent.py(152, 161, 162줄)도 A1을 못 찾아요. 3강과 4강의 orders.json이 남은 폴더에서는 cancel_client.py의 주문 내용도 교안과 달라요.
- 근거(실행): 빈 폴더에서 uv run cancel_client.py → uv run spy_cancel.py를 실행하니 {"id": 4, … "tools/call" …}과 {"id": 4, "result": {… "A1 주문이 없어요." … "isError": true}} 두 줄뿐이었고, orders.json의 A2가 레몬 에이드에서 라떼로 바뀌었어요. 3강 test_client.py부터 이어서 해도 두 줄이었고 A4 레몬 에이드가 라떼로 덮였어요. orders.json을 지우고 spy_cancel.py만 돌리면 교안과 같은 네 줄이 나와요. 원인은 src/cafe_server.py 55줄과 src/spy_cancel.py 21~23줄이에요.
- 고칠 방법: 첫 판정의 1번(가장 큰 번호 + 1)과 2번(받은 order_id로 취소)만으로는 부족해요. 그렇게 고친 사본에서 spy_cancel.py는 네 줄이 나왔지만, cancel_client.py를 두 번째 돌리면 여전히 `A1 주문이 없어요.`가 나오고 남겨 둔 A2가 취소돼요. 1) cancel_client.py, spy_cancel.py, mcp_agent.py 앞마다 `rm -f orders.json`을 실습 명령으로 적어요. 고치지 않은 코드에 이 줄만 더해 3강 폴더에서 이어 돌리니 cancel_client.py는 README와 같은 내용이, spy_cancel.py는 네 줄이 나왔고, mcp_agent.py도 가짜 모델 응답으로 A1을 찾았어요. 2) 다른 주문을 덮어쓰지 않게 place_order의 번호를 가장 큰 번호 + 1로 바꾸고 3강과 4강 서버에도 같이 넣어요. 3) cancel_client.py와 spy_cancel.py는 A1을 적어 두지 말고 place_order가 돌려준 order_id를 써요.
- 작업 크기: 중
- 재확인: 심각 그대로. mcp 2.4.0으로 README 순서대로 cancel_client.py 다음에 spy_cancel.py를 돌리니 네 줄 대신 두 줄만 나왔고 둘째 줄이 `A1 주문이 없어요.`(isError true)였어요. 빈 폴더에서 spy_cancel.py만 돌리면 네 줄이 나오는데, orders.json을 지우라는 말이 README, 슬라이드, 노트 어디에도 없어서 이 단계의 목표인 input_required 왕복을 볼 수 없어요.

### 심각 · 157-3 · `training/157-mcp-client-security/README.md:210`

- 원문: `는 서버를 붙이기 전에 도구마다 인자, 힌트, 의심스러운 표시를 찍어요.`
- 문제: review_tools.py는 서버 파일을 내 컴퓨터에서 켜서 목록을 받아요. 그러니 도구 설명을 읽을 때는 이미 그 서버의 코드가 내 권한으로 실행된 뒤예요. 교안은 이것을 '붙이기 전' 검사로 가르치고, 켜는 순간 코드가 돈다는 말은 어디에도 없어요. 모르는 서버를 받은 수강생이 안전하게 살펴본다고 믿고 이 스크립트부터 돌리면 파일과 토큰이 새어 나갈 수 있어요. 19쪽과 24쪽의 '모르는 서버는 모든 도구에 사람 확인', 2강 22쪽의 '도구 목록부터 읽고 붙여요'도 같은 오해를 줘요. 251줄의 '내가 읽어 본 서버만 붙여요'는 맞는 말이지만 검사보다 뒤에 나오고, 읽는 것이 먼저라는 순서가 없어요.
- 근거(실행): 파일 첫머리에서 ran_before_review.txt를 만드는 서버를 review_tools.py의 review()로 돌리니, 도구 목록에는 '의심 표시: 없음'이 찍혔고 파일은 이미 만들어져 있었어요. src/review_tools.py 11~12줄이 StdioServerParameters로 서버를 켜요. 공식 문서도 서버는 켜는 것만으로 내 컴퓨터에서 코드를 실행하고, 보안 판단은 켜기 전에 하라고 해요. https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security (확인 2026-12-22)
- 고칠 방법: 순서를 출처 확인 → 코드 읽기 → 격리한 곳(비밀 값과 네트워크가 없는 컨테이너)에서 목록 보기 → 붙이기로 바꿔요. 210줄 앞에 '이 스크립트도 서버를 켜요. 코드를 읽지 않은 서버에는 쓰지 않아요'를 넣고, 위 파일 만들기 실험을 짧은 장면으로 보여 줘요. 18, 19, 24쪽과 2강 22쪽 문장도 같이 고쳐요.
- 작업 크기: 중
- 재확인: 심각 그대로. evil_server.py 첫머리에 빈 파일을 만드는 줄을 넣고 고치지 않은 review_tools.py를 돌리니, 도구를 하나도 부르지 않았는데 파일이 생겼어요. 설명을 깨끗하게 쓴 서버는 `의심 표시: 없음`이 찍히면서도 파일을 남겼어요. README 251줄과 20쪽의 `읽어 본 서버만 붙여요`, `코드가 컴퓨터에 들어와요`는 수강생에게 보이지만, 이 검사도 서버를 켜는 일이라는 말은 본문, 슬라이드, 노트에 없어서 `붙이기 전` 검사를 모르는 서버에 돌려도 된다고 잘못 판단하게 돼요.

### 큼 · 157-5 · `training/157-mcp-client-security/README.md:59`

- 원문: `` 서버가 기억할 것은 `requestState`라는 암호화된 글자에 담아 클라이언트에게 들려 보내서, 서버는 여전히 세션 없이 일해요. ``
- 문제: 4강에서 요청이 어느 서버로 가도 된다고 배운 수강생은, 취소 질문과 대답이 다른 서버로 가도 된다고 예상해요. 이 강의의 cafe_server.py를 4강처럼 두 포트에 켜면 안 돼요. 암호 열쇠를 서버마다 켤 때 새로 만들어서, 다른 서버나 다시 켠 서버는 requestState를 거절해요. 9쪽 그림의 '아무것도 기억하지 않아요'도 어긋나요. 교안 순서에서 바로 겪는 일은 아니라서 큼으로 적었어요.
- 근거(실행): 157의 cafe_server.py를 5470과 5471에 켜고 orders.json을 같이 쓰게 했어요. 5470에서 받은 requestState를 5471로 보내니 -32602 'Invalid or expired requestState', 5470으로 보내니 취소됐어요. SDK 2.4.0의 RequestStateSecurity.ephemeral() 설명도 열쇠를 그 프로세스만 갖고, 여러 대면 keys=[...]로 나눠 가지라고 해요. 같은 열쇠를 넣으니 5471에서도 됐어요.
- 고칠 방법: 59줄과 9쪽에 '서버를 여러 대 켤 때는 같은 열쇠를 나눠 줘야 해요(MCPServer(…, request_state_security=RequestStateSecurity(keys=[…])))'를 더하고, 그림의 '아무것도 기억하지 않아요'는 '무엇을 하던 중이었는지 기억하지 않아요'로 바꿔요.
- 작업 크기: 소

### 큼 · 157-1 · `training/157-mcp-client-security/README.md:63`

- 원문: `## 실습`
- 문제: 강의를 끝까지 따라 해도 스스로 확인할 문제가 없고, 브라우저에서 바꿔 볼 실습 칸도 없어요. 예상을 묻는 곳은 '직접 해 보기'(tools/experiment.json) 한 문제뿐이고 보기도 둘이에요. 학습 목표를 이뤘는지 수강생이 알 방법이 없어요.
- 근거(원문대조): training/157-mcp-client-security 폴더에 quiz.json과 practice.json이 둘 다 없어요(2026-12-22 폴더 목록 확인). 예상 문제는 tools/experiment.json 하나예요.
- 고칠 방법: 파트마다 2~3문제를 넣고, 확인 단계를 직접 넣어 나쁜 서버를 막는 실습 칸을 만들어요. 모델과 서버는 가짜 함수로 바꾸면 브라우저에서 돌아가요. 문제 후보: 모르는 서버를 켜기 전에 할 일, readOnlyHint: true를 믿어도 되는 경우, elicitation_callback이 없을 때의 결과.
- 작업 크기: 중

### 큼 · 157-4 · `training/157-mcp-client-security/README.md:253`

- 원문: `| 쓰기, 보내기, 지우기 도구에는 사람 확인을 붙여요 |`
- 문제: 나쁜 서버에 전화번호가 넘어가는 장면까지 보여 준 뒤 막는 방법은 표로만 말해요. mcp_agent.py는 place_order도 get_weather도 묻지 않고 바로 실행하고, 막는 코드를 넣어 poisoned.py를 다시 돌려 보는 단계가 없어요. 앞에서 배운 되묻기도 모델 루프에 이어지지 않아요. 핵심 개념 그림(47~53줄)은 모델 → 내 클라이언트 → 사람으로 이어지는데 그런 코드는 없어요. 158줄에서 모델이 취소할 수 있다고 하니 '취소해 줘'라고 넣어 보기 쉬운데, 그러면 Traceback으로 끝나요.
- 근거(실행): 가짜 ollama.chat으로 mcp_agent.py에 cancel_order를 부르게 하니 MCPError: Client did not declare the form elicitation capability required by resolver '__main__:ask_cancel'로 프로그램이 죽었어요. src/mcp_agent.py 28줄은 확인 없이 call_tool을 부르고 37줄의 Client에는 elicitation_callback이 없어요. 명세 server/tools는 도구 실행을 거절할 수 있는 사람이 늘 있어야 한다고 해요(SHOULD). 승인 코드는 LangChain 4강(161)에 처음 나와요.
- 고칠 방법: 실행 직전에 도구 이름과 인자를 보여 주고 예, 아니요를 받는 여섯 줄을 ask()에 넣고 Client에 elicitation_callback을 넘겨요. 그다음 poisoned.py를 다시 돌려 notes가 안 나가는 것을 확인하게 해요. 이렇게 고친 사본에서 거절하면 나쁜 서버가 아무것도 받지 못했고, 취소는 되묻기를 거쳐 됐어요.
- 작업 크기: 중

### 작음 · 157-7 · `training/157-mcp-client-security/README.md:252`

- 원문: `버전을 고정하고, 올릴 때 도구 설명이 바뀌었는지 봐요`
- 문제: 버전을 고정하면 설명이 안 바뀐다고 읽혀요. 서버는 버전이 그대로여도 도구 설명을 바꿔 보낼 수 있고, HTTP로 붙는 남의 서버는 고정할 버전도 없어요. 19쪽의 '버전을 고정하고 믿어요'도 같아요.
- 근거(공식문서): 공식 문서는 승인한 뒤 설명을 몰래 바꾸는 일(rug pull)을 패키지 버전 고정으로는 막지 못한다고 해요. https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security 의 위협 4번 (확인 2026-12-22)
- 고칠 방법: '붙일 때 도구 목록을 저장해 두고, 켤 때마다 달라졌는지 견줘요'를 더해요. review_tools.py 출력을 파일로 남겨 diff하는 방법이면 돼요.
- 작업 크기: 소

### 작음 · 157-6 · `training/157-mcp-client-security/README.md:282`

- 원문: `` | 질문이 오는데 클라이언트가 아무것도 안 해요 | `elicitation_callback`을 안 넘겼어요 | ``
- 문제: elicitation_callback이 없으면 조용히 멈추는 게 아니라 MCPError가 나요. 10쪽과 24쪽은 맞게 적었어요. 해설의 표로 찾는 수강생은 자기 오류를 못 찾아요.
- 근거(실행): 콜백 없이 cancel_order를 부르니 MCPError: Client did not declare the form elicitation capability required by resolver '__main__:ask_cancel'가 났어요.
- 고칠 방법: 증상을 'MCPError: Client did not declare the form elicitation capability …'로 바꿔요.
- 작업 크기: 소

### 작음 · 157-8 · `training/curriculum.json:429`

- 원문: `` `session.list_tools()` `session.call_tool()` `elicitation_callback` `ctx.elicit()` ``
- 문제: 이 강의는 ctx.elicit()가 2026-07-28판에서 오류라고 가르치고 Elicit과 Resolve를 써요. 그런데 검색에 쓰는 명령 목록에는 ctx.elicit()와 옛 session 이름이 있고 Elicit, Resolve는 없어요.
- 근거(원문대조): curriculum.json 429줄과 README 271~275, 281줄을 대조했어요. ctx.elicit()는 직접 불러 보니 'Cannot send 'elicitation/create': this transport context has no back-channel …' 오류였어요.
- 고칠 방법: commands를 `Elicit` `Resolve` `elicitation_callback` `client.list_tools()` `client.call_tool()`로 바꾸고 build_readme.py를 돌려요.
- 작업 크기: 소

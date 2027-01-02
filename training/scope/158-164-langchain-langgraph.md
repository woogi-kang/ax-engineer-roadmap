# 158~164 LangChain과 LangGraph 범위

158~164 LangChain과 LangGraph(1~7강)는 `langchain` 1.7.0, `langchain-ollama` 1.2.0을 쓰고, `langgraph`는 함께 설치된 1.3.6이에요(2027-01-02에 설치, 2026-12-21에는 1.3.5). 모델은 `init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)`로 만들고, 옛 `langchain.chains`, `AgentExecutor`, `langchain.llms`는 쓰지 않아요(1강에서 실제 오류로만 보여요). 158 직접 만든 도구 호출 반복문과 `create_agent` 비교, 159 메시지 객체·`usage_metadata`·`stream`·`ChatPromptTemplate`·`batch`·`with_structured_output`, 160 `langchain-postgres` 0.0.19의 `PGEngine`·`PGVectorStore`(테이블 `lc_chunks`, RAG 과목의 `chunks`와 따로)·`filter`·`as_retriever`, 161 `@tool`, `create_agent`의 `system_prompt`, `langchain[mcp]`의 `MCPAdapter`(베타. 도구 호출과 MCP 3강의 쇼핑몰 서버를 `mcp` 2.4.0으로 같은 프로젝트에서 실행하고, 관리가 끝난 `langchain-mcp-adapters`의 `MultiServerMCPClient`는 바꿔 읽는 법만 보여요), `ToolCallLimitMiddleware`·`ModelCallLimitMiddleware`·`HumanInTheLoopMiddleware`, 162 `StateGraph`·`TypedDict` 상태·조건부 엣지·`stream_mode="updates"`·`MessagesState`와 `InMemorySaver`, 163 `interrupt()`·`Command(resume=…)`·`get_state()`·`PostgresSaver`(`vdb` 컨테이너)·이어서 실행할 때 노드가 처음부터 다시 실행되는 문제와 환불 직후 꺼졌을 때의 멱등 키(`crash_refund.py`, FastAPI 10강에서 배운 것), 164 콜백으로 실행 기록 모으기(`BaseTracer`), 데이터셋과 평가 함수, `langsmith.anonymizer.create_anonymizer`로 가리기를 다뤄요. LangSmith 계정과 키는 요구하지 않아요. 계정이 있어야 하는 출력은 넣지 않고, 같은 일을 내 컴퓨터에서 해요. 리듀서, 병렬 노드, 하위 그래프, 비동기 체크포인터, Prompt Hub는 다루지 않아요.

## 강의마다 넣은 실무 방식

고른 기준은 `COURSE-WORKFLOW.md`의 "실무에서 쓰는 방식 고르기"예요. 문서는 날짜를 따로 적지 않았으면 2027-01-03에 확인했고, 링크는 강의 README에 있어요.

| 강의 | 넣은 것 | 뺀 것과 이유 | 확인한 공식 문서 |
| :---: | --- | --- | --- |
| 158 | `uv.lock`을 저장소에 넣고 `uv sync --locked`로 설치하기, 한 패키지씩 올리고 평가하기, 우리 함수 안에서만 LangChain 쓰기, 호출 횟수 정하기 | 횟수 제한은 161, 추적은 164에서 만들어요. `langchain-classic`과 LlamaIndex, Pydantic AI 같은 다른 프레임워크는 다루지 않아요 | uv 동기화, LangChain 버전 정책 |
| 159 | 제한 시간, 다시 보낼 횟수, 동시에 보낼 수와 실패한 항목 구분하기, 원래 응답에서 잘린 답 확인하기 | 보내는 속도와 고객별 한도는 232, 비용 기록은 170에서 다뤄요. `MessagesPlaceholder`, 비동기 호출, 캐시는 다루지 않아요 | LangChain Models와 ChatOllama. OpenAI 배포 점검과 모델 종료 안내는 2026-12-22 |
| 160 | 테이블을 SQL 파일로 관리하기, 항상 같은 id로 저장하기, 답 길이 제한하기 | 여러 조각을 한 번에 바꾸고 지우는 코드는 233에 있어요. loader와 text splitter는 RAG 과목과 결과를 비교하려고 빼고 147의 `chunks.py`를 그대로 써요 | langchain-postgres README, PGVectorStore 문서 |
| 161 | 승인을 기다리는 상태를 데이터베이스에 저장하기, 주문에 멱등 키 보내기, 승인한 사람을 확인하고 기록하기, `thread_limit`으로 대화 전체의 횟수 제한하기 | `PostgresSaver`로 바꾸는 일은 163에서 해요. 승인 화면과 알림, 오래된 요청의 만료 처리는 다루지 않아요 | LangChain 사람 승인, 기본 미들웨어, MCP |
| 162 | 추측하기 어려운 `thread_id`와 본인 확인, 데이터베이스 저장과 보관 기한, 게시 전 사람 확인, 상태에는 원래 데이터만 넣기 | 사람 확인과 데이터베이스 저장은 163에서 만들어요. 저장한 대화를 정리하는 프로그램은 다루지 않아요 | LangGraph 상태 저장, 그래프 설계 |
| 163 | 결제 서버에 멱등 키 보내기, 승인 권한을 서버에서 확인하고 기록하기, 오래 기다린 신청 알리기, 끝난 기록 지우기, 배포 전에 기다리는 요청 확인하기 | 권한 확인 코드는 173에 있어요. 승인 화면, `AsyncPostgresSaver`, 이전 상태로 되돌리기는 다루지 않아요 | LangGraph Interrupts, Fault tolerance, Checkpointers, Graph API |
| 164 | 가릴 항목 넓히기, 기록의 일부만 보내기, 신고받은 리뷰를 데이터셋에 더하기, PR마다 채점하기 | 자동 채점은 172, 모델에도 개인정보를 보내지 않는 방법은 173에서 배워요. 계정이 없어서 LangSmith 화면과 `ls_eval.py`의 출력은 넣지 않았어요 | LangSmith 가리기, 일부만 보내기, 에이전트로 보내기, 빠른 시작 |

"""모집 질문에 답하는 작은 에이전트예요. AgentCore Runtime이 부르는 주소 두 개를 가져요."""
import json
import os

from fastapi import FastAPI, Header
from openai import OpenAI
from pydantic import BaseModel

client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"])
MODEL = os.environ["MODEL_NAME"]
NOTICE = {"모집 기간": "3월 2일부터 3월 13일까지", "회비": "한 학기 3만 원", "모임": "매주 목요일 18시, 학생회관 302호"}
TOOL = {
    "type": "function",
    "function": {
        "name": "find_notice",
        "description": "모집 공고에서 한 항목을 찾아요",
        "parameters": {
            "type": "object",
            "properties": {"item": {"type": "string", "enum": list(NOTICE)}},
            "required": ["item"],
        },
    },
}
SYSTEM = "동아리 모집 안내예요. find_notice로 찾은 내용만 한 문장으로 답해요."
app = FastAPI()
sessions: dict[str, list] = {}


class Ask(BaseModel):
    prompt: str


@app.get("/ping")
def ping():
    return {"status": "Healthy"}


@app.post("/invocations")
def invoke(ask: Ask, x_amzn_bedrock_agentcore_runtime_session_id: str = Header("local")):
    messages = sessions.setdefault(x_amzn_bedrock_agentcore_runtime_session_id, [{"role": "system", "content": SYSTEM}])
    messages.append({"role": "user", "content": ask.prompt})
    used = []
    for _ in range(4):
        reply = client.chat.completions.create(model=MODEL, messages=messages, tools=[TOOL], temperature=0).choices[0].message
        messages.append(reply.model_dump(exclude_none=True))
        if not reply.tool_calls:
            return {"response": reply.content, "status": "success", "used": used}
        for call in reply.tool_calls:
            item = json.loads(call.function.arguments).get("item")
            used.append(item)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": NOTICE.get(item, "공고에 없어요")})
    return {"response": "답을 끝내지 못했어요", "status": "error", "used": used}

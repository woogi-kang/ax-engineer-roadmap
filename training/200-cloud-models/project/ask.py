import os

from openai import OpenAI

client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"])

answer = client.chat.completions.create(
    model=os.environ["MODEL_NAME"],
    messages=[
        {"role": "system", "content": "동아리 모집 안내예요. 한 문장으로 답해요. 모집은 3월 2일부터 13일까지예요."},
        {"role": "user", "content": "모집은 언제까지예요?"},
    ],
)
print(answer.choices[0].message.content)
print(answer.usage.prompt_tokens, answer.usage.completion_tokens)

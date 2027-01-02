import asyncio
import json

from mcp import Client

URL = "http://127.0.0.1:8000/mcp"


async def main() -> None:
    async with Client(URL) as client:
        print("맞춘 명세 버전:", client.protocol_version)

        print("== 리소스 ==")
        for resource in (await client.list_resources()).resources:
            print("-", resource.uri, resource.description)
        for template in (await client.list_resource_templates()).resource_templates:
            print("-", template.uri_template, template.description)
        products = await client.read_resource("products://today")
        print("products://today →", products.contents[0].text)

        print("== 주문하고 주문 리소스 읽기 ==")
        order = await client.call_tool("place_order", {"product": "스프링노트", "qty": 2})
        order_id = order.structured_content["order_id"]
        detail = await client.read_resource(f"orders://{order_id}")
        print(f"orders://{order_id} →", detail.contents[0].text)

        print("== 프롬프트 ==")
        for prompt in (await client.list_prompts()).prompts:
            print("-", prompt.name, [(a.name, a.required) for a in prompt.arguments])
        got = await client.get_prompt("review_reply", {"review": "스프링노트가 튼튼해요!"})
        print(got.messages[0].role, "→")
        print(got.messages[0].content.text)


asyncio.run(main())

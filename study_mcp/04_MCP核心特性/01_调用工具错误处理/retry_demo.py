import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

from init_llm import deepseek_llm


async def test_no_retry():
    client = MultiServerMCPClient({
        "remote_server": {
            "transport": "http",
            "url": "http://localhost:8001/mcp",
        },
        # "handler_tool_error": False,  # 不触发重试机制 ，直接返回异常信息,程序停止
    })

    tools = await client.get_tools()

    agent = create_agent(
        model=deepseek_llm,
        tools=tools
    )

    response = await agent.ainvoke({
        "messages": [{"role": "user", "content": "帮我查一下用户 u999 的信息"}]
    })

    print("response:", response)
    print(f"Agent 回答: {response['messages'][-1].content}")


async def test_retry():
    client = MultiServerMCPClient({
        "remote_server": {
            "transport": "http",
            "url": "http://localhost:8001/mcp",
        },
    })
    tools = await client.get_tools()

    agent = create_agent(
        model=deepseek_llm,
        tools=tools
    )

    response = await agent.ainvoke({
        "messages": [{"role": "user", "content": "帮我查一下数据库中关于'空调'的信息"}]
    })

    print("response:", response)
    print(f"Agent 回答: {response['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(test_no_retry())
    asyncio.run(test_retry())

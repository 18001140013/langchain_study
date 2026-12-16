"""
MCP Client（AI Agent）

客户端只需将 Token 放入 headers 即可完成认证，无需理解 JWT 内部结构。
将Token 放入 HTTP 请求头，连接 MCP Server 并调用工具。
"""

import asyncio

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from init_llm import deepseek_llm

# 1. 将从 gen_token.py 输出的 JWT Token 粘贴到这里
JWT_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJhZ2VudC0wMTEiLCJpc3MiOiJteS1jb21wYW55LWF1dGgtc2VydmVyIiwiaWF0IjoxNzk3NDEzNjg4LCJleHAiOjE3OTc0MTcyODgsImF1ZCI6ImludGVybmFsLW1jcC1zZXJ2ZXIifQ.Hyqr32o5NEkxOYSIFTDgXjhQ8l2y_t9JkadOhIPRQ3qq0YFsPWnETLSte-igxWCyzuSfTLJdImfhEzDyz-0Bul0Q2gaxR5hDi8SKBLJwxdwhNWyoV2u2aVrQSubeMng2kN6QhxTBWbVGeQOPGDMipTYZXJfC9aV72XscweRjE0CNcvdrqaWvC-KzKrZ_lR1lXScmFuwwFO5DlvN40-1zoYt3H7pxC9zCFgaw7ObPnSmV-L3ILtVx6n4veXQQWBQnbkbmObshKybvcYCN6Ngm8IQMIGHyJxxbZq79AUUG6c_eXqwTkf8kZj3k5rk0yYsyivB_xmDc9BvHrG4ritys4w"


# 2. 创建 MCP 客户端，通过 headers 携带 Bearer Token
async def main():
    client = MultiServerMCPClient(
        {
            "internal_tools": {
                "transport": "http",
                "url": "http://localhost:8001/mcp",
                # 将 Token 放入 Authorization 请求头
                "headers": {
                    "Authorization": f"Bearer {JWT_TOKEN}",
                },
            }
        }
    )

    # 获取工具列表并创建 Agent
    tools = await client.get_tools()

    agent = create_agent(
        deepseek_llm,
        tools
    )

    # 场景 1：查询员工信息
    response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "帮我查一下员工 E001 的信息"}]}
    )
    print(f"Agent 回复: {response['messages'][-1].content}")

    print("=" * 50)

    # 场景 2：查询部门预算
    response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "技术部的预算使用情况如何？"}]}
    )
    print(f"Agent 回复: {response['messages'][-1].content}")

if __name__ == "__main__":
    asyncio.run(main())

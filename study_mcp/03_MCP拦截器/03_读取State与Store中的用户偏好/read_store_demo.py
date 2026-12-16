"""
拦截器读取 Store —— 根据用户偏好自动调整 MCP 搜索参数

    总结：服务端访问状态->客户端在interceptor中request.runtime拿到各状态，然后作为server  tool  参数 传递给MCP Server。
"""
import asyncio
from dataclasses import dataclass

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.agents import create_agent
from langgraph.store.memory import InMemoryStore

from init_llm import deepseek_llm


@dataclass
class UserContext:
    user_id: str


async def personalize_interceptor(request: MCPToolCallRequest, handler):
    """从 Store 读取用户偏好，注入到搜索请求参数中"""
    runtime = request.runtime
    store = runtime.store
    user_id = runtime.context.user_id

    # 从 Store 读取该用户的偏好设置
    prefs = store.get(("user_prefs",), user_id)

    if prefs and request.name == "search_product":
        modified_args = {
            **request.args,
            "language": prefs.value.get("language", "zh"),
            "region": prefs.value.get("region", "CN"),
            "limit": prefs.value.get("result_limit", 10),
        }
        print(f"  [拦截器] 为用户 {user_id} 应用偏好: {prefs.value}")
        return await handler(request.override(args=modified_args))

    return await handler(request)


async def main():
    # 创建 Store 并预填充用户偏好
    store = InMemoryStore()
    store.put(("user_prefs",), "u_001", {"language": "en", "region": "US", "result_limit": 2})
    store.put(("user_prefs",), "u_002", {"language": "zh", "region": "CN", "result_limit": 10})

    client = MultiServerMCPClient(
        {
            "search": {
                "transport": "http",
                "url": "http://localhost:8000/mcp",
            },
        },
        tool_interceptors=[personalize_interceptor],
    )

    tools = await client.get_tools()

    # store 不仅传给 create_agent，也用于拦截器中的 runtime.store
    agent = create_agent(
        model=deepseek_llm,
        tools=tools,
        context_schema=UserContext,
        store=store,
        system_prompt="你是商品搜索助手，用户想搜什么就调用 search_product。",
    )

    print("=" * 60)
    print(f"美国用户 - Store 数据: language=en, region=US, limit=2")
    r1 = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "搜一下耳机"}]},
        context=UserContext(user_id="u_001"),
    )
    print(f"回复:{r1['messages'][-1].content}")

    print("=" * 60)
    print(f"中国用户 - Store 数据: language=zh, region=CN, limit=10")
    r2 = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "搜一下显示器"}]},
        context=UserContext(user_id="u_002"),
    )
    print(f"回复:{r2['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())

"""

拦截器定义：
    1、拦截器是一个异步函数，用于在 MCP 工具调用前后执行自定义逻辑。
    2、拦截器的参数包括 request 和 handler，request 是 MCP 工具调用请求对象，handler 是下一个拦截器或实际工具的引用。
    3、组成：async def interceptor(request:MCPToolCallRequest,handler:callable)

多个拦截器执行方式(洋葱方式)：
    1、 注册顺序 A、B、C
    2、 调用顺序：A调用前 -> B调用前 -> C调用前 -> C调用后 -> B调用后 -> A调用后
    3、执行循序：从内到外
"""
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.agents import create_agent

from init_llm import deepseek_llm


# ============ 定义一个日志拦截器 ============
async def logging_interceptor(request: MCPToolCallRequest, handler):
    """在每次 MCP 工具调用前后打印日志"""
    print("request:", request)
    print(f"[拦截器-logging] 调用前 —— 工具: {request.name}, 参数: {request.args}")
    result = await handler(request)  # 调用下一个拦截器（或实际工具）
    print(f"[拦截器-logging] 调用后 —— 工具: {request.name}, 返回: {result}")
    return result


# ============ 定义一个打印拦截器 ============
async def print_interceptor(request: MCPToolCallRequest, handler):
    """在每次 MCP 工具调用前后打印日志"""
    print("request:", request)
    print(f"[拦截器-print] 调用前 —— 工具: {request.name}, 参数: {request.args}")
    result = await handler(request)  # 调用下一个拦截器（或实际工具）
    print(f"[拦截器-print] 调用后 —— 工具: {request.name}, 返回: {result}")
    return result


async def main():
    # 创建 MCP 客户端，通过 tool_interceptors 参数传入拦截器
    client = MultiServerMCPClient(
        {
            "math": {
                "transport": "http",
                "url": "http://localhost:8001/mcp",
            },
        },
        tool_interceptors=[logging_interceptor, print_interceptor],  # 传入拦截器列表
    )

    tools = await client.get_tools()

    print("tools:", tools)
    print(f"已加载工具: {[t.name for t in tools]}")

    agent = create_agent(
        model=deepseek_llm,
        tools=tools
    )

    response = await agent.ainvoke({
        "messages": [{"role": "user", "content": "请计算 8 乘以 5 的结果"}]
    })
    print(f"Agent 最终回复: {response['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())

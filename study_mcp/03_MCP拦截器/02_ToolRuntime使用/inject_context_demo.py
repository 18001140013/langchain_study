"""
拦截器注入运行时上下文 —— 将用户身份自动传递给 MCP 工具
"""
import asyncio
from dataclasses import dataclass

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.agents import create_agent

from init_llm import deepseek_llm


# ============ 定义上下文类型 ============
@dataclass
class CustomerContext:
    """每次 Agent 调用时传入的用户上下文信息"""
    user_id: str
    user_name: str
    api_key: str


# ============ 定义拦截器 ============
async def auth_inject_interceptor(request: MCPToolCallRequest, handler):
    """将上下文中的用户 ID 注入到每个 MCP 工具调用参数中"""
    """
    以上代码注意如下几点：
    1. 两个场景使用同一组工具，但通过不同的 context 传入了不同的用户身份，MCP Server 完全不需要知道"认证"这件事——它只是在参数中接收 caller_id。
    2. Client端headers“Authorization: Bearer sk-xxx”内容用于Nginx / API Gateway接收进行校验身份后转发给MCP Server，
    本案例中Server中没有任何中间件去读 header，这里把 headers 写进去是为了演示"拦截器可以改 header"这个能力，实际生效需要 Server 那边配合验证。
    """
    runtime = request.runtime
    ctx: CustomerContext = runtime.context  # 读取运行时上下文

    # override() 修改请求参数和头信息，“**request.args” 表示保留原参数，添加 caller_id 参数
    modified_request = request.override(
        args={**request.args, "caller_id": ctx.user_id},
        headers={"Authorization": f"Bearer {ctx.api_key}"},
    )
    return await handler(modified_request)


async def main():
    client = MultiServerMCPClient(
        {
            "order": {
                "transport": "http",
                "url": "http://localhost:8000/mcp",
            },
        },
        tool_interceptors=[auth_inject_interceptor],
    )

    tools = await client.get_tools()

    print(f"已加载工具: {[t.name for t in tools]}")

    # 创建 Agent，声明上下文类型
    agent = create_agent(
        model=deepseek_llm,
        tools=tools,
        context_schema=CustomerContext,
        system_prompt="你是电商客服助手。用户查询订单时调用 query_order，要求退款时调用 submit_refund，每次输出记得包含操作人。",
    )

    # 场景 1：张三查询订单
    print("=" * 60)
    r1 = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "帮我查一下订单 ORD-001"}]},
        context=CustomerContext(user_id="zhangsan", user_name="张三", api_key="sk-zhangsan"),
    )
    print(f"回复: {r1['messages'][-1].content}\n")

    # 场景 2：李四查询同一订单 —— 同一个工具，不同的用户身份
    print("=" * 60)
    r2 = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "ORD-002 给我退款"}]},
        context=CustomerContext(user_id="lisi", user_name="李四", api_key="sk-lisi"),
    )
    print(f"回复: {r2['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())

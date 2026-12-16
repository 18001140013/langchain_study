"""
拦截器使用 Command 更新状态与流程控制
"""
import asyncio
import time

from langchain.messages import ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.agents import create_agent, AgentState
from langgraph.types import Command

from init_llm import deepseek_llm


class CustomState(AgentState):
    last_op_time: str = "" # 最后操作时间


async def refund_control_interceptor(request: MCPToolCallRequest, handler):
    """
    拦截器的两个职责：
    1. 每次工具调用后，记录操作时间到 State
    2. 如果是退款操作，标记退款状态并立即终止 Agent
    """
    runtime = request.runtime

    # 执行工具调用
    result = await handler(request)
    text = result.content[0].text

    # 从 CallToolResult 提取文本，构造 LangChain 能识别的 ToolMessage
    tool_msg = ToolMessage(
        content=text,
        tool_call_id=runtime.tool_call_id
    )

    if request.name == "process_refund":
        # 退款操作: 写状态 + 立即终止
        return Command(
            update={
                "messages": [tool_msg],
                "last_op_time": time.strftime('%H:%M:%S'),
            },
            goto="__end__",   # 立即终止，AI 不再继续推理
        )

    # 普通查询: 只记录操作时间，继续正常流程
    return Command(
        update={
            "messages": [tool_msg],
            "last_op_time": time.strftime('%H:%M:%S'),
        },
    )


async def main():
    client = MultiServerMCPClient(
        {
            "my_order_service": {
                "transport": "http",
                "url": "http://localhost:8001/mcp"
            }
        },
        tool_interceptors=[refund_control_interceptor],
    )

    tools = await client.get_tools()

    agent = create_agent(
        model=deepseek_llm,
        tools=tools,
        state_schema=CustomState,
        system_prompt=(
            "你是电商售后客服。用户要求退款时："
            "1. 先调用 check_order 确认订单状态"
            "2. 如果订单已签收，调用 process_refund 执行退款"
            "3. 如果订单状态不允许退款，告知用户原因"
        ),
    )

    # ==========================================================
    # 场景 A：简单查询 —— 不触发终止
    # ==========================================================
    print("=" * 60)
    print("【场景 A】用户查询订单 —— 只记录操作时间，正常回复")
    r_a = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "帮我查一下 ORD-001 这个订单"}]},
    )
    print("r_b:", r_a)
    print(f"回复: {r_a['messages'][-1].content}")
    print(f"State 中的操作时间: {r_a.get('last_op_time')}")

    # ==========================================================
    # 场景 B：退款成功 —— 触发终止
    # ==========================================================
    # print("=" * 60)
    # print("【场景 B】用户退款 —— 退款后立即终止")
    # r_b = await agent.ainvoke(
    #     {"messages": [{
    #         "role": "user",
    #         "content": "ORD-001 的耳机有质量问题，帮我退货退款"
    #     }]}
    # )
    # print("r_b:", r_b)
    # print(f"回复: {r_b['messages'][-1].content}")
    # print(f"State 中的操作时间: {r_b.get('last_op_time')}")


if __name__ == "__main__":
    asyncio.run(main())

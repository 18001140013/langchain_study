"""
批量数据导入 —— 进度通知演示

总结：
    human->model->tool
                ->callbacks->result // 进度通知是本地流程
                ->model
    1、进度可以通过服务和工具区分：
        服务名：import_svc
        工具名：import_orders
    2、日志可以通过区分：
        服务名：import_svc
        日志级别：info, debug, warning, error

注意：
    MCP Server端定义工具中“ctx.info”...和“ctx.report_progress”必须加上await，因为这些方法底层实现是异步的。
    MCP Client端 Callbacks 指定的两个方法“on_progress”和“on_logging_message”也需要指定为异步方法，底层调用这些方法时也是异步调用，否则报错。
"""
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.callbacks import Callbacks, CallbackContext, LoggingMessageNotificationParams
from langchain.agents import create_agent

from init_llm import deepseek_llm


async def on_progress(
        progress: float,
        total: float | None,
        message: str | None,
        context: CallbackContext,
):
    """收到 Server 发来的进度通知时，打印进度条"""
    # print("progress:", progress)
    # print("total:", total)
    # print("message:", message)
    # print("context:", context)

    tool_info = f" ({context.tool_name})" if context.tool_name else ""

    percent = progress / total * 100

    # 输出：【进度】：MCP服务名称：import_svc，调用工具： (import_orders) 进度: 25.0 % - 消息：正在执行阶段：解压文件
    print(f"【进度】：MCP 服务名称：{context.server_name}，调用工具：{tool_info} 进度: {percent}% - 消息：{message}")


async def on_logging_message(params: LoggingMessageNotificationParams, context):
    """处理 Server 端发来的日志"""
    # 【日志】：MCP服务名称：import_svc[日志级别：info]  [日志内容：{'msg': 'Server端正在执行阶段: 解压文件', 'extra': None}]
    print(f"【日志】：MCP服务名称：{context.server_name}  [日志级别：{params.level}]  [日志内容：{params.data}]")


async def main():
    client = MultiServerMCPClient(
        {
            "import_svc": {
                "transport": "http",
                "url": "http://localhost:8000/mcp",
            },
        },
        callbacks=Callbacks(
            on_progress=on_progress,
            on_logging_message=on_logging_message
        ),
    )

    tools = await client.get_tools()
    agent = create_agent(
        model=deepseek_llm,
        tools=tools,
        system_prompt=(
            "你是数据管理助手。用户要进行数据导入时，调用 import_orders 工具。"
        ),
    )

    response = await agent.ainvoke({
        "messages": [{
            "role": "user",
            "content": "帮我把 orders.zip 这个文件导入到系统里"
        }]
    })
    print(f"Agent 回复: {response['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())

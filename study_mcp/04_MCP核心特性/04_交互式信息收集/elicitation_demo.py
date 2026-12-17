"""
Elicitation 交互式信息收集 —— 控制台真实输入

以下代码关于定义的“on_elicitation”方法的参数解释如下：

1.“mcp_context: RequestContext”:MCP SDK原始请求上下文，这是 MCP 协议层的底层对象，绝大多数情况下用不到它。 它包含当前 MCP 连接的底层信息（session、request_id 等），仅在需要直接操作 MCP session 时才用到，比如发送额外的协议消息。
2.“params: ElicitRequestParams”：Server端发来的询问内容，包含 Server 端 ctx.elicit() 发来的所有信息。
3.“context: CallbackContext”:LangChain 适配器的回调上下文，包含 server_name（MCP Server 名称）和 tool_name（正在执行的工具名）。

"""
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.callbacks import Callbacks, CallbackContext
from langchain.agents import create_agent
from mcp.shared.context import RequestContext
from mcp.types import ElicitRequestParams, ElicitResult

from init_llm import deepseek_llm


async def on_elicitation(
        mcp_context: RequestContext,
        params: ElicitRequestParams,
        context: CallbackContext,
) -> ElicitResult:
    """处理 Server 发来的询问 —— 用户在控制台中输入选择"""
    print(f"{'=' * 50}")
    print("mcp_context:", mcp_context)
    print("params:", params)
    print("context:", context)

    print(f"  [系统询问] {params.message}")

    # 从 Schema 中提取用户选择的选项列表
    schema = params.requestedSchema
    options = schema["properties"]["value"]["enum"]

    if options:
        # 打印选项列表
        for i, opt in enumerate(options, 1):
            print(f"  {i}. {opt}")

        # 让用户输入选项编号，输入无效则反复提示
        while True:
            choice = input(f"  请输入选项编号 (1-{len(options)}): ").strip()
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(options):
                    selected = options[idx]
                    break
            except ValueError:
                pass
            print(f"  输入无效，请输入 1 到 {len(options)} 之间的数字")

        print(f"  你选择了: {selected}")
    else:
        # 没有枚举选项时，自由输入
        selected = input(f"  请输入: ").strip()

    print(f"{'=' * 50}")

    # 这里的action可以是
    # accept：用户选择了选项
    # cancel：用户取消了询问
    # decline：用户拒绝了询问
    return ElicitResult(
        action="accept",
        content={"value": selected}
    )


async def main():
    client = MultiServerMCPClient(
        {
            "import_svc": {
                "transport": "http",
                "url": "http://localhost:8000/mcp"
            }
        },
        callbacks=Callbacks(
            on_elicitation=on_elicitation
        ),
    )

    tools = await client.get_tools()
    agent = create_agent(
        model=deepseek_llm,
        tools=tools,
        system_prompt="你是数据管理助手。用户要导入文件时调用 import_file 工具。文件名从用户消息中提取。",
    )

    print("开始导入文件...")
    response1 = await agent.ainvoke({
        "messages": [{"role": "user", "content": "帮我把 orders.zip 文件导入到系统里"}]
    })
    print(f"Agent 回复: {response1['messages'][-1].content}")

    print("开始列出已导入文件...")
    response2 = await agent.ainvoke({
        "messages": [{"role": "user", "content": "帮我列出所有已导入的文件"}]
    })
    print(f"Agent 回复: {response2['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())

"""
以上代码注意：

Resources 使用方式：client.get_resources("server_name", uris=[...]) 按 URI 读取指定资源。
        blob.as_string() 获取文本内容，blob.metadata["uri"] 获取资源 URI。
Prompts 使用方式：client.get_prompt("server_name", "prompt_name", arguments={...}) 加载模板并传入参数。
        返回的 Message 列表通过 msgs[0].content 获取模板文本。同样可以注入 System Prompt，让 Agent 的输出统一格式。
"""
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from init_llm import deepseek_llm


async def main():
    client = MultiServerMCPClient({
        "my_stock_server": {
            "transport": "http",
            "url": "http://localhost:8000/mcp",
        },
    })

    # ============================================================
    # 第 1 步：加载 Resources → 注入 System Prompt
    # Resources 提供"背景知识"，Agent 从 System Prompt 中直接获取
    # ============================================================
    blobs = await client.get_resources(
        "my_stock_server",
        uris=["research://methodology", "market://overview"]
    )

    context = ""
    for blob in blobs:
        print("blob:", blob)
        print("blob.metadata:", blob.metadata)
        print("blob.mimetype:", blob.mimetype)
        print("URI:", blob.metadata['uri'])
        print("内容：", blob.as_string())

        context += blob.as_string() + "\n"

    print("已加载资源：")
    for b in blobs:
        print(f"  {b.metadata['uri']} ({b.mimetype})")

    # ============================================================
    # 第 2 步：加载 Prompt → 作为输出格式要求
    # Prompt 提供"格式规范"，Agent 按模板输出分析报告
    # ============================================================
    msgs = await client.get_prompt("my_stock_server", "analysis_report", arguments={"stock_name": "目标股票"})
    print("msgs:", msgs)

    output_template = msgs[0].content

    print("\n已加载提示模板")

    # ============================================================
    # 第 3 步：加载 Tools → Agent 自主调用
    # ============================================================
    tools = await client.get_tools()
    print(f"已加载工具: {[t.name for t in tools]}")

    # ============================================================
    # 第 4 步：创建 Agent
    # Resources 和 Prompt 都被注入 System Prompt
    # ============================================================
    system_prompt = f"""你是一位专业的股票分析师。

                    请遵循以下分析方法论进行股票分析：
                    {context}

                    输出分析报告时，请严格按照以下格式：
                    {output_template}
                    """

    agent = create_agent(
        model=deepseek_llm,
        tools=tools,
        system_prompt=system_prompt
    )

    # ============================================================
    # 第 5 步：用户提问，Agent 自动使用 Tools 并按要求格式输出
    # ============================================================
    response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "帮我搜索特斯拉的股票代码，然后做一个详细分析"}]})

    print("response:", response)
    print("【分析结果】")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())

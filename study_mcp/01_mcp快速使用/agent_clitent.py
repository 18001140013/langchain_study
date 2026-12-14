"""
LangChain Agent 集成 MCP
同时连接数学工具和天气工具两个 MCP Server

有了MCP Server，下一步是用 MultiServerMCPClient 连接它、加载工具、传给 Agent。核心模式三步走：

1. 创建一个 MultiServerMCPClient ，配置服务器的 transport 和连接参数。
2. await 使用 client.get_tools() 加载所有服务器上的工具，转换为 LangChain BaseTool 列表。
3. 把工具列表传给 create_agent() ，Agent 就能自主发现和调用这些工具。

"""
import asyncio

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from init_llm import deepseek_llm


async def main():
    """Server 配置参数

    transport	str	mcp传输协议，默认“stdio”，支持“stdio”、“http”、“sse”、“streamable-http”
    host	str/None	HTTP模式专属参数，表示监听地址，默认值为“127.0.0.1”，生产环境可以改为“0.0.0.0”
    port	int/ None	HTTP模式专属参数，表示监听端口，默认8000
    path	str/ None	HTTP模式专属参数，表示MCP端点路径，默认为“/mcp”
    show_banner	bool	是否在启动时打印FastMCP 横幅 Logo。默认值True
    log_level	str/ None	默认值None，日志级别，如 "DEBUG"、"INFO"、"WARNING"

    """

    # 1. 创建 MCP 客户端——通过字典配置多个 Server 的连接信息
    client = MultiServerMCPClient(
        {
            "math": {
                # stdio 本地子进程通信
                "transport": "stdio",
                # 指定所使用的 Python 解释器路径
                "command": "/Users/terminus/miniconda3/envs/langchain_v1.2/bin/python",
                # MCP Server 脚本的绝对路径
                "args": ["/Users/terminus/03_python/ai_code/langchain_study/study_mcp/01_mcp快速使用/math_server.py"],
                # 传给子进程的环境变量，确保 UTF-8 编码
                "env": {
                    "PYTHONIOENCODING": "utf-8",
                },
            },
            "weather": {
                "transport": "http",  # HTTP 远程通信
                "url": "http://localhost:8000/mcp",  # 指定远程 HTTP 服务器的 URL
            },
        }
    )

    # 2. 从所有已配置的 Server 中加载工具，转换成 LangChain BaseTool 列表
    tools = await client.get_tools()

    print(f"加载到的工具: {tools}")

    # 3. 像使用普通 LangChain Tool 一样传入 Agent
    agent = create_agent(
        model=deepseek_llm,
        tools=tools,
    )

    # 4. Agent 调用时，MCP 工具和普通 LangChain 工具无区别
    math_response = await agent.ainvoke({"messages": [{"role": "user", "content": "计算 (3 + 5) × 12 的结果"}]})
    weather_response = await agent.ainvoke({"messages": [{"role": "user", "content": "上海今天的天气怎么样？"}]})
    #
    print("math_response", math_response)
    print("weather_response", weather_response)
    #
    print(f"数学结果: {math_response['messages'][-1].content}")
    print(f"天气结果: {weather_response['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())

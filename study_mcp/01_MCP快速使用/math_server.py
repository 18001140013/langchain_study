"""
客户端以子进程方式启动此脚本，通过标准输入/输出通信
"""
from fastmcp import FastMCP

# 创建一个 MCP Server 实例，名为 "Math"
mcp = FastMCP("Math")


@mcp.tool()
def add(a: int, b: int) -> int:
    """将两个数字相加"""
    return a + b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """将两个数字相乘"""
    return a * b

if __name__ == "__main__":
    # 以 stdio 模式启动
    mcp.run(transport="stdio")

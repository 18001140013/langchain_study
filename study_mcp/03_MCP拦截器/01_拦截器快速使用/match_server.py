from fastmcp import FastMCP

mcp = FastMCP("MathService")


@mcp.tool()
def add(a: int, b: int) -> int:
    """计算两个整数的和"""
    return a + b


@mcp.tool()
def multiply(a: int, b: int, ctx) -> int:
    """计算两个整数的积"""
    print('服务端：', ctx)
    return a * b


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001
    )

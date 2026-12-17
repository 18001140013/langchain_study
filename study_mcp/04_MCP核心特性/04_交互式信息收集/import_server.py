"""
文件导入 MCP Server —— Elicitation 交互式冲突确认
"""
from fastmcp import FastMCP, Context

mcp = FastMCP("文件导入服务")

EXISTING_FILES = ["orders.zip"]

@mcp.tool()
async def list_files() -> str:
    """列出所有已导入的文件"""
    return f"已导入文件: {EXISTING_FILES}"

@mcp.tool()
async def import_file(filename: str, ctx: Context) -> str:
    """导入数据文件。遇到同名文件时通过 Elicitation 请求用户确认。"""

    # 检测到同名文件，询问用户如何处理
    if filename in EXISTING_FILES:

        result = await ctx.elicit(
            message=f"文件 {filename} 已经存在，请选择处理方式：",
            response_type=["覆盖已有文件", "跳过该文件", "取消导入"],
        )

        if result.action == "cancel":
            return "导入已取消"

        if result.action == "decline":
            return f"文件 {filename} 已跳过（用户未做选择）"

        # accept：拿到了用户选择
        choice = result.data
        print(f"用户选择: {choice}")

        if choice == "覆盖已有文件":
            return f"文件 {filename} 导入成功"
        elif choice == "跳过该文件":
            return f"文件 {filename} 已跳过"
        elif choice == "取消导入":
            return "导入已取消"

if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8000
    )

"""
批量导入 MCP Server —— 模拟数据导入的耗时操作，发送进度和日志通知
"""
import asyncio
from fastmcp import FastMCP, Context

mcp = FastMCP("数据导入服务")

# 导入流程分为 4 个阶段
IMPORT_STAGES = ["解压文件","校验字段", "写入数据库"]

@mcp.tool()
async def import_orders(filename: str, ctx: Context) -> str:
    """导入订单数据文件,导入过程较长，通过 progress 通知客户端实时进度。
    Args:
        filename: 订单数据文件名，例如 "orders_2026Q3.csv"
        ctx: MCP 上下文对象，用于发送进度和日志通知
    Returns:
        导入完成的统计信息，例如 "成功导入 10000 条记录，失败 23 条"
    """
    total = 100

    await ctx.info(f"开始导入文件: {filename}") # 发送日志通知到客户端，也会打印到服务端控制台
    await ctx.debug(f"开始导入文件: {filename}")
    await ctx.warning(f"开始导入文件: {filename}")
    await ctx.error(f"开始导入文件: {filename}")

    await ctx.report_progress(0, total, f"准备处理 {filename}")

    accumulated = 0

    for stage_name in IMPORT_STAGES:
        accumulated += 25 #共3个阶段，每个阶段25%进度
        await ctx.info(f"Server端正在执行阶段: {stage_name}")
        await asyncio.sleep(3) # 模拟阶段执行时间
        await ctx.report_progress(accumulated, total, f"正在执行阶段：{stage_name}") # 发送进度通知到客户端

    await ctx.report_progress(100, total, "导入完成")

    return "文件导入完成"


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8000
    )

"""
MCP Server —— 演示工具报错重试与不重试

"""
import random

from fastmcp import FastMCP

mcp = FastMCP("我的MCP服务")

# 模拟数据库
USERS = {"u001": "张三", "u002": "李四", "u003": "王五"}


@mcp.tool()
def get_user(user_id: str) -> str:
    """根据用户ID查询用户信息"""
    if user_id not in USERS:
        raise ValueError(f"用户 {user_id} 不存在，请确认ID是否正确")
    return f"用户信息: ID={user_id}, 姓名={USERS[user_id]}"


# 临时性故障工具，模拟数据库查询失败，随机报错
@mcp.tool()
def search_database(keyword: str) -> str:
    """数据库查询工具
    """
    if random.random() < 0.3:
        return f"查询成功，找到与'{keyword}'相关的10条记录"
    else:
        raise RuntimeError("网络波动了，数据库连接超时，重试一下即可")

if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001
    )

"""
MCP Server（Resource Server）
配置 JWTVerifier 用公钥验证 Token，对外暴露受保护的工具。
"""

"""
MCP Server 服务端：
    所有请求必须携带有效的 JWT Token，否则返回 401。
    1. 服务端配置认证，使用公钥认证Token。
    2. 校验发行方issuer、接收方audience、签名算法algorithm是否一致。
"""
from fastmcp import FastMCP
from fastmcp.server.auth import JWTVerifier

# 1. 配置：将 gen_token.py 输出的公钥内容完整粘贴到这里（包含 BEGIN/END 行）
PUBLIC_KEY = """-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEArRD6GNaceun+X7lPqPn7
34kdCB+YXeLWVYNZb1h88VK45bm+L7Zk+kf943uNOi/TSuzimxglF8V99t+GxzFA
ae44BldB1UGqO7KK7RJQ9u3ARRYkk5yZiT2YyObysxcoNVpTwQQUBSLkOt/QvAzv
vAyRlUEW0ZKc8GjDUcW6RFAAKIDgZwaKGqP7AZJjLsEoIdjC/QsIrbmRMkrsS5YO
truc4or3X1lQS70wmSHa8690vTxvpP3lvyl1gXqJAvo3OjC1OA2E26CEqcaxtImk
l6YYNbTKZB+tsTRwSsErXrpZaIFk+Qhv+UhCwl38u38XLGwITH544lwkB53NBpwl
PwIDAQAB
-----END PUBLIC KEY-----"""

# 2. 创建 JWTVerifier 认证提供方
auth = JWTVerifier(
    public_key=PUBLIC_KEY,  # 用这个公钥验证 JWT 签名
    issuer="my-company-auth-server",  # 只接受由此签发方签发的 Token，这里要与 gen_token.py 中的 issuer 一致
    audience="internal-mcp-server",  # 只接受签发给本服务的 Token，这里要与 gen_token.py 中的 audience 一致
    algorithm="RS256",  # 签名算法，需与签发时一致
)

# 3. 创建带认证的 MCP 服务器
mcp = FastMCP("Internal Tools Server", auth=auth)

# 模拟的企业数据
EMPLOYEE_DB = {
    "E001": {"name": "张三", "department": "技术部", "position": "高级工程师"},
    "E002": {"name": "李四", "department": "财务部", "position": "财务经理"},
    "E003": {"name": "王五", "department": "市场部", "position": "市场总监"},
}

BUDGET_DB = {
    "技术部": {"total": 5000000, "used": 3200000, "remaining": 1800000},
    "财务部": {"total": 1500000, "used": 900000, "remaining": 600000},
    "市场部": {"total": 3000000, "used": 2100000, "remaining": 900000},
}


# 4. 定义受保护的工具
@mcp.tool()
async def query_employee(employee_id: str) -> str:
    """查询员工基本信息。

    参数:
        employee_id: 员工编号，例如 E001
    """
    employee = EMPLOYEE_DB.get(employee_id)
    if employee is None:
        return f"未找到员工编号为 {employee_id} 的记录"
    return (
        f"员工信息：姓名={employee['name']}，"
        f"部门={employee['department']}，"
        f"职位={employee['position']}"
    )


@mcp.tool()
async def query_department_budget(department: str) -> str:
    """查询部门预算信息。

    参数:
        department: 部门名称，例如 "技术部"
    """
    budget = BUDGET_DB.get(department)
    if budget is None:
        return f"未找到部门 '{department}' 的预算记录"
    return (
        f"部门预算：总额={budget['total'] / 10000}万，"
        f"已用={budget['used'] / 10000}万，"
        f"剩余={budget['remaining'] / 10000}万"
    )


# 5. 启动服务器
if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001
    )

"""使用@tool装饰器定义工具
    1注释使用谷歌风格描述各参数，可以提升模型对参数的准确率
    2装饰器@tool('name') 可以自定义工具名
"""

from langchain.agents import create_agent
from langchain_core.tools import tool
from init_llm import deepseek_llm


@tool("get_employee_info")
def get_employee_info(employee_id: str) -> str:
    """
    根据员工ID查询员工的详细信息，包括姓名、部门和职位。

    Args:
        employee_id (str): 员工的唯一标识ID，例如 'E001'

    Returns:
        str: 包含员工详细信息的JSON字符串
    """
    # 模拟一个简单的数据库
    mock_employee_database = {
        "E001": {"name": "张三", "department": "技术部", "position": "高级软件工程师", "email": "zhangsan@company.com"},
        "E002": {"name": "李四", "department": "市场部", "position": "市场经理", "email": "lisi@company.com"},
        "E003": {"name": "王五", "department": "人力资源部", "position": "招聘专员", "email": "wangwu@company.com"}
    }

    print(f"正在查询数据库，员工ID: {employee_id}")

    # 查询数据库
    employee_record = mock_employee_database.get(employee_id)

    if employee_record:
        # 返回格式化的员工信息
        return employee_record
    else:
        return f"未找到ID为 {employee_id} 的员工信息"


# 创建Agent
agent = create_agent(
    model=deepseek_llm,
    tools=[get_employee_info],
    system_prompt="你是一个助手，你可以查询员工的详细信息。",
)

resp = agent.invoke({"messages": [{"role": "user", "content": "请帮我查一下员工E001的详细信息"}]})

print("resp", resp)

print(resp["messages"][-1].content)

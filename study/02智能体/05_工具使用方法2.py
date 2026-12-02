"""使用Pydantic模型定义工具 限制了：参数类型、精准范围。
    1 使用Pydantic定义 每个参数的描述与强类型，
        -定义类继承BaseModel 参数模型
        -定义类属性 类型Optional,传参Field()
        -定义类函数-校验函数，校验模型返回的字段值，并加以修改，@field_validator

    2 @tool(args_schema=class) 去设置工具参数
"""

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call, ModelRequest, ModelResponse
from pydantic import BaseModel, Field, field_validator
from typing import Literal, Optional
from langchain_core.tools import tool
import json
from init_llm import deepseek_llm


# 1.定义复杂的工单查询参数模型
# Optional：类型标记 type|None，Field:标记函数，BaseModel = Pydantic
# Literal：字面值，只能是这里面的值
class TicketQueryInput(BaseModel):
    """工单查询输入参数 - 支持多种筛选条件"""
    ticket_id: Optional[str] = Field(
        default=None,
        description="工单ID"
    )
    assigner: Optional[str] = Field(
        default=None,
        description="负责人姓名"
    )
    status: Optional[Literal["open", "in_progress", "resolved", "closed"]] = Field(
        default=None,
        description="工单状态: open(待处理), in_progress(处理中), resolved(已解决), closed(已关闭)"
    )
    priority: Optional[Literal["low", "medium", "high", "urgent"]] = Field(
        default=None,
        description="优先级: low(低), medium(中), high(高), urgent(紧急)"
    )

    @field_validator("ticket_id")
    def convert_ticket_id_to_upper(cls, v: Optional[str]) -> Optional[str]:
        """将工单ID转换为大写"""
        return v.upper() if v else None


# 2. 使用@tool装饰器定义工具，并通过args_schema指定参数模型
@tool(args_schema=TicketQueryInput)
def query_tickets(
        ticket_id: Optional[str] = None,
        assigner: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
) -> str:
    """
    查询工单系统，支持多条件筛选。

    此工具用于从工单管理系统中检索符合特定条件的工单信息。
    至少需要提供一个筛选条件，否则返回最近创建的工单。
    """
    try:
        # 模拟一个简单的工单数据库
        mock_tickets_db = [
            {"ticket_id": "TK2025012001", "assigner": "张三", "title": "登录页面加载缓慢", "status": "open",
             "priority": "low"},
            {"ticket_id": "TK2025012002", "assigner": "李四", "title": "用户头像上传失败", "status": "open",
             "priority": "medium"},
            {"ticket_id": "TK2025011901", "assigner": "张三", "title": "支付成功通知未发送", "status": "resolved",
             "priority": "high"},
            {"ticket_id": "TK2025011902", "assigner": "马六", "title": "订单查询接口返回空值", "status": "closed",
             "priority": "high"},
        ]

        filtered_tickets = mock_tickets_db

        if ticket_id:
            filtered_tickets = [t for t in filtered_tickets if t["ticket_id"] == ticket_id]

        if assigner:
            filtered_tickets = [t for t in filtered_tickets if t["assigner"] == assigner]

        if status:
            filtered_tickets = [t for t in filtered_tickets if t["status"] == status]

        if priority:
            filtered_tickets = [t for t in filtered_tickets if t["priority"] == priority]

        if not filtered_tickets:
            return "未找到符合条件的工单"

        # 格式化返回结果
        result = {
            "total_count": len(filtered_tickets),
            "tickets": filtered_tickets
        }

        return json.dumps(result, ensure_ascii=False, indent=2)  # 对象转json字符串

    except Exception as e:
        return f"查询工单时发生错误: {str(e)}"

@wrap_model_call
def print_model_request(request: ModelRequest, handler) -> ModelResponse:
    print(request)
    return handler(request)

# 3.创建智能体
agent = create_agent(
    model=deepseek_llm,
    tools=[query_tickets],
    middleware=[print_model_request],
    system_prompt="你是一个助手，你可以查询工单系统的工单信息。",
)

# 下面这个装饰器没写完（也没导入 on_chat_model_start），先注释掉

# 4. 测试智能体
# 4.1 测试基本功能
# response1 = agent.invoke({"messages": [{"role": "user", "content": "请帮我查一下TK2025012001工单的详细信息"}]})
# print("response1 content", response1["messages"][-1].content)
#
# response2 = agent.invoke({"messages": [{"role": "user", "content": "请帮我查一下张三负责的工单"}]})
# print("response2 content", response2["messages"][-1].content)
#
# response3 = agent.invoke({"messages": [{"role": "user", "content": "请帮我查一下所有高优先级的工单"}]})
# print("response3 content", response3["messages"][-1].content)
#
# response4 = agent.invoke({"messages": [{"role": "user", "content": "请帮我查一下所有关闭工单"}]})
# print("response4 content", response4["messages"][-1].content)

# 打印要传给模型的schema
print(query_tickets.args_schema.model_json_schema())

# 4.2 测试 Pydantic 参数验证
response5 = agent.invoke({"messages": [{"role": "user", "content": "请帮我查一下tk2025012001工单的详细信息"}]})
print(response5)
# print("response5 content", response5["messages"][-1].content)

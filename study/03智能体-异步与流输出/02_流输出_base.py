"""stream流输出
    stream_model: "values", "updates", "checkpoints", "tasks", "debug", "messages", "custom"
"""

from langchain.agents import create_agent
from langchain.tools import tool
from typing import Dict, Any

from init_llm import deepseek_llm, qwen_llm_local


@tool
def query_customer_data(customer_id: str) -> Dict[str, Any]:
    """
    查询客户基本信息
    Args:
        customer_id: 客户ID，用于唯一标识客户
    Returns:
        包含客户基本信息的字典，如姓名、等级、加入日期等
    """
    # 模拟数据库查询
    return {"name": "张三", "level": "VIP", "join_date": "2023-01-15"}


@tool
def check_order_history(customer_id: str) -> Dict[str, Any]:
    """
    查询客户订单历史
    Args:
        customer_id: 客户ID，用于唯一标识客户
    Returns:
        包含客户订单历史的字典，如总订单数、总花费等
    """
    return {"total_orders": 15, "total_spent": 25800.00}


@tool
def get_current_promotions() -> Dict[str, Any]:
    """
    获取当前可用促销活动
    Returns:
        包含当前可用促销活动的字典，如活动名称、有效日期等
    """
    return {
        "promotions": ["老用户优惠", "会员专属折扣"],
        "valid_until": "2027-01-31"
    }


# 创建客户服务Agent
customer_service_agent = create_agent(
    model=qwen_llm_local,
    tools=[query_customer_data, check_order_history, get_current_promotions]
)

'''values、updates模式：
'''
for chunk in customer_service_agent.stream(
        {"messages": [{"role": "user", "content": "查询客户ID为 CUST123456 的完整信息和可用优惠"}]},
        # stream_mode="values"  # 一条一条message返回，每条都是全的message列表
        # stream_mode="updates"  # 一条一条message返回，每条只返回本此对话单条message
        stream_mode="updates"
):
    print(chunk)
    print("-" * 50)

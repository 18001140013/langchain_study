"""Agent动态修改提示词
方法3：中间件中根据条件动态设置 dynamic_prompt
步骤：1 定义一个AgentContext->TypeDict 结构
     2 agent设置：context_schema，// 定义运行时上下文有哪些数据，是一个TypedDict类型
     3 在装饰器@dynamic_prompt modelRequest.runtime.context获取到
     4 然后将dynamic_prompt以中间件形式添加进：middle_ware
     5 在invoke函数 字段context设置=AgentContext结构的数据
提示词作用：
        给智能体指定：角色和使命
        提示词帮助模型提供了任务背景，将答案范围缩小，提升了推理速度与准确度。
"""

from langchain.agents import create_agent
from langchain.agents.middleware import dynamic_prompt, ModelRequest
from langchain_core.tools import tool
from typing import TypedDict
import json

from init_llm import deepseek_llm, qwen_llm_local


# 工具1：模拟查询订单信息
@tool
def query_order_info(order_id: str) -> str:
    """根据订单ID查询订单的详细信息，包括状态、商品列表和创建时间。"""
    # 模拟数据库查询结果
    order_database = {
        "ORD123456": {"status": "已发货", "items": ["手机X1"], "create_time": "2025-01-15"},
        "ORD654321": {"status": "待付款", "items": ["耳机Y1"], "create_time": "2025-01-18"}
    }
    order_data = order_database.get(order_id)
    if order_data:
        return json.dumps(order_data, ensure_ascii=False)
    else:
        return f"错误：未找到订单 {order_id}。"


# 工具2：模拟检索常见问题解答
@tool
def search_faq(keyword: str) -> str:
    """根据关键词从知识库中检索相关的政策条款或解决方案。"""
    # 模拟FAQ知识库
    faq_knowledge_base = {
        "退货": "支持7天无理由退货，商品需完好且包装齐全。",
        "保修": "电子产品享受1年免费保修服务。",
        "发货": "下单后48小时内发货，偏远地区可能延迟。"
    }
    # 简单关键词匹配
    for topic, answer in faq_knowledge_base.items():
        if topic in keyword:
            return answer
    return f"未找到与'{keyword}'直接相关的政策，请尝试其他关键词或联系人工客服。"


# 定义运行时上下文的数据结构
class AgentContext(TypedDict):
    query_type: str  # 用于动态判断问题类型，例如 'normal'（普通用户） 或 'vip'（vip用户）


# 动态提示词中间件：根据问题类型调整Agent的“角色”和回答策略
@dynamic_prompt
def dynamic_support_prompt(request: ModelRequest) -> str:
    """
    根据 query_type 生成不同的系统提示词。
    """
    # print("request:", request)
    query_type = request.runtime.context.get("query_type", "normal")
    base_instruction = "你是一名专业的电商客服助手。请根据工具查询结果，准确、清晰地回答用户问题。"

    if query_type == "vip":
        # 针对复杂或需要升级处理的问题
        return f"""{base_instruction}
                当前角色：高级支持专员
                工作要求：
                1.深度分析：仔细分析用户描述，识别潜在的根本问题。
                2.精准分类：将问题明确归类（如“物流问题”、“产品质量”、“售后申请”）。
                3.方案规划：若工具能解决，提供具体步骤；若需人工，明确告知后续流程。
                请使用更专业、严谨的语言。
                """
    else:
        # 针对常规客服问题
        return f"""{base_instruction}
                当前角色：一线客服助手
                工作要求：
                1.快速响应：优先使用工具获取订单/政策信息。
                2.直接解答：对于明确问题（如退货、物流），直接给出基于知识的答案。
                3.简洁友好：回复要简单明了，避免复杂术语。
                保持友好和高效的沟通风格。
                """


if __name__ == "__main__":
    """创建客服助手Agent"""
    # 创建带有动态提示词中间件的Agent
    agent = create_agent(
        model=deepseek_llm,
        tools=[query_order_info, search_faq],  # 工具列表
        middleware=[dynamic_support_prompt],  # 挂载动态提示词中间件
        context_schema=AgentContext  # 关联上下文schema
    )

    """演示动态提示词效果"""
    # user_query = "我的订单ORD123456还没收到，包装破损了怎么办？"
    user_query = "我的订单ORD654321已签收，但是物品坏了怎么办？"
    print(f"用户问题：{user_query}\n")

    print("场景一：普通客服模式 (query_type: 'normal')")
    result_normal = agent.invoke(
        {"messages": [{"role": "user", "content": user_query}]},
        context={"query_type": "normal"}  # 标准模式
    )

    # print("result_normal:", result_normal)
    # 提取Agent的最后一条回复
    final_response_normal = result_normal["messages"][-1].content
    print(final_response_normal)

    print("\n" + "=" * 50)

    print("场景二：VIP模式 (query_type: 'vip')")
    result_vip = agent.invoke(
        {"messages": [{"role": "user", "content": user_query}]},
        context={"query_type": "vip"}
    )
    # print("result_vip:", result_vip)
    # 提取Agent的最后一条回复
    final_response_vip = result_vip["messages"][-1].content
    print(final_response_vip)

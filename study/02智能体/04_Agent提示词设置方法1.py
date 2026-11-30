from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.graph.state import CompiledStateGraph

from init_llm import deepseek_llm

"""Agent增加提示词
方法1：invoke消息列表开头增加：system 角色的消息
"""


@tool
def get_weather(city: str) -> str:
    """获取指定城市的天气信息。"""
    return f"{city}的天气为晴朗，25°C。"


agent: CompiledStateGraph = create_agent(deepseek_llm, tools=[get_weather])

resp = agent.invoke({
    "messages": [
        {"role": "system",
         "content": "你是一个天气查询助手，只回答天气相关的问题，其他问题请直接回答：我不清楚这问题答案哈。"},
        {"role": "user", "content": "100加上50等于多少？"}

    ]
})

print(resp)
print(resp["messages"][-1].content)

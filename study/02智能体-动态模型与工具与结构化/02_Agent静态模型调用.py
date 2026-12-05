"""智能体：静态模型调用
"""

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.graph.state import CompiledStateGraph


@tool
def get_weather(city: str) -> str:
    """获取指定城市的天气信息。"""
    return f"{city}的天气为晴朗，25°C。"


# 通义千问线下模型
qwen_llm_local = init_chat_model(
    model="qwen3:8b",
    model_provider="ollama",
    base_url="http://localhost:11434",
)

agent: CompiledStateGraph = create_agent(qwen_llm_local, tools=[get_weather])

print(type(agent))  # CompiledStateGraph

resp: dict = agent.invoke({"messages": [{"role": "user", "content": "查询北京的天气"}]})
print(type(resp))  # dict
print(resp)

"""
上下文对象 context
注意：
    1.上下文对象 context 只会共享于一轮对话内，不会在多轮对话之间共享。
    2.上下文对象 context 可以在工具函数中使用，用于传递额外的信息给模型。
"""
from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.prebuilt import ToolRuntime
from pydantic import BaseModel

from init_llm import qwen_llm_local


# 上下文对象
class UserInfo(BaseModel):
    name: str
    level: int


@tool
def get_weather_info(city_name: str, runtime: ToolRuntime[UserInfo]) -> str:
    """
    获取当前城市天气信息 根据用户身份区分
    Args
        city_name: 要查询的城市名
         runtime: LangChain运行时对象，用于访问状态和上下文。
                               这是一个“隐藏参数”，LLM不会直接看到，但工具函数可以使用。
    Return:
         str:返回当前城市天气信息
    """

    context = runtime.context

    return f'{city_name} 天气晴朗的很！' if context and context.level == 1 else f'{city_name} 天气暴风雪的很！'


agent = create_agent(model=qwen_llm_local,
                     tools=[get_weather_info],
                     context_schema=UserInfo,  # 3种结构：dict类型、pydantic类型、dataclass类型
                     )

response1 = agent.invoke(input={"messages": [{"role": "user", "content": "查询北京的天气怎么样?"}]},
                         context={'name': '华子', 'level': 1})
print(response1['messages'][-1].content)

response2 = agent.invoke(input={"messages": [{"role": "user", "content": "查询北京的天气怎么样?"}]})
print(response2['messages'][-1].content)

# 多有对话遍历
# for message in response['messages']:
#     message.pretty_print()

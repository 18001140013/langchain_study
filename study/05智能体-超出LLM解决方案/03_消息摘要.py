"""消息摘要
    中间件 SummarizationMiddleware 继承 AgentMiddleware 会在 before_model 中触发总结。

    1 Summarize Message(消息摘要）的出现正是为了在“保留历史信息”与“控制 token 消耗”之间找到平衡.
    2 消息摘要方式通过 LLM 生成对话历史的浓缩摘要，替代原始的旧消息，既减少了 token 占用，又保留了核心上下文。
    3 SummarizationMiddleware支持的参数解释如下，
        具体可以参考：https://docs.langchain.com/oss/python/langchain/middleware/built-in#summarization
"""
from langchain.agents import create_agent, AgentState
from langchain.agents.middleware import after_model, SummarizationMiddleware, before_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.runtime import Runtime

from init_llm import deepseek_llm


@before_model
def print_before_model_state(state: AgentState, runtime: Runtime) -> dict | None:
    # 打印当前消息
    print("before_model_state：", state)

    messages = state["messages"]

    return {"messages": messages}


@after_model
def print_after_model_state(state: AgentState, runtime: Runtime) -> dict | None:
    # 打印当前消息
    print("after_model_state：", state)

    messages = state["messages"]

    return {"messages": messages}


@tool
def get_weather(city: str) -> str:
    """
    获取指定城市的天气
    Args:
        city (str): 要查询天气的城市名称

    Returns:
        str: 包含城市天气信息的字符串
    """
    return f"{city}的天气是晴朗的，温度是25摄氏度"


agent = create_agent(
    model=deepseek_llm,
    tools=[get_weather],
    middleware=[
        print_before_model_state,
        print_after_model_state,

        SummarizationMiddleware(
            model=deepseek_llm,
            trigger=('messages', 5),  # 当消息数量超过5条时触发总结
            keep=('messages', 2),  # 保留最后2条消息
            summary_prompt="请总结以下对话内容：{messages}"
        )
    ],
    checkpointer=InMemorySaver()
)

config = {"configurable": {"thread_id": "session_001"}}

# 模拟对话
response1 = agent.invoke({"messages": [{"role": "user", "content": "你好，我是张三"}], }, config=config)
print(response1["messages"][-1].content)

print("***" * 20)
response2 = agent.invoke({"messages": [{"role": "user", "content": "今天北京天气好吗？"}]}, config=config)
print(response2["messages"][-1].content)

print("***" * 20)
response3 = agent.invoke({"messages": [{"role": "user", "content": "我的名字叫什么？"}]}, config=config)
print(response3["messages"][-1].content)
print("***" * 20)
for message in response3["messages"]:
    message.pretty_print()
print("***" * 20)

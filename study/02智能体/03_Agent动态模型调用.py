"""智能体：动态模型调用
    1、给智能体添加一个中间件：@wrap_model_call
    原理：钩子函数，智能体每次访问模型前回调，待第4条消息访问时切换模型。
    2、 @wrap_model_call 函数参数：ModelRequest 返回参数：ModelResponse
        request下的state字段是一个消息列表 从中获取条件。
    3、通过request.override(model=) 覆盖掉请求对象中的数据，然后通过handler()拿到返回数据
"""

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call, ModelRequest, ModelResponse
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.language_models import BaseChatModel
from langgraph.graph.state import CompiledStateGraph

from env_util import DEEPSEEK_BASE_URL, DEEPSEEK_API_KEY


@tool
def get_current_location() -> str:
    """获取当前位置。"""
    return "当前位置为北京市。"


@tool
def get_weather(city: str) -> str:
    """获取指定城市的天气信息。"""
    return f"{city}的天气为晴朗，5°C。"


# 通义千问线下模型
qwen_llm_local = init_chat_model(
    model="qwen3:8b",
    model_provider="ollama",
    base_url="http://localhost:11434",
)

# deepseek线上模型
deepseek_llm: BaseChatModel = init_chat_model(
    model="deepseek-chat", model_provider="deepseek",
    api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL, )


# 1. 定义动态模型选择中间件, 循环invoke模型前都会触发。
@wrap_model_call
def dynamic_model_selection(request: ModelRequest, handler) -> ModelResponse:
    """根据对话消息数动态选择模型"""
    # 获取当前对话内容
    # current_messages = request.state["messages"]
    # print(f"当前对话内容: {current_messages}")

    # 获取当前对话消息数
    message_count = len(request.state["messages"])

    print(f"当前对话消息数: {message_count}")

    if message_count >= 3:
        # 对话消息数超过2条，切换至更强大的模型处理复杂对话
        model = deepseek_llm
    else:
        model = qwen_llm_local

    return handler(request.override(model=model))


# 2. 创建Agent，并传入动态模型选择中间件
agent: CompiledStateGraph = create_agent(
    qwen_llm_local,
    tools=[get_current_location, get_weather],  # 集成工具
    system_prompt="你是一个助手，可以帮助用户回答各种问题。",
    middleware=[dynamic_model_selection]  # 挂载中间件
)

# 模拟一个对话的调用，包含获取当前位置和天气信息
resp: dict = agent.invoke({"messages": [{"role": "user", "content": "获取当前位置，并告诉我天气情况"}]})

print(type(resp))  # dict

print(f'返回结果：{resp['messages'][-1].content}')

# 格式化输出所有消息
for msg in resp["messages"]:
    msg.pretty_print()

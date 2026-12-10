"""
该案例展示如何使用 HumanInTheLoopMiddleware 来对工具调用进行人工审批，调用工具时需要人工介入确认。
"""

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from init_llm import deepseek_llm


# ===== 1. 定义工具 =====
@tool
def get_weather(city: str) -> str:
    """获取指定城市的天气信息。"""
    return f"{city}的天气为晴朗，25°C。"


@tool
def read_file(file_path: str) -> str:
    """读取指定文件"""
    return f"文件 {file_path} 已成功读取！"


@tool
def delete_file(file_path: str) -> str:
    """删除指定文件"""
    return f"文件 {file_path} 已成功删除！"


# ===== 2. 创建带人机协同的智能体 =====
agent = create_agent(
    model=deepseek_llm,
    tools=[get_weather, read_file, delete_file],
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "read_file": False,  # 读取文件不需要人工确认
                # 默认：['approve', 'edit', 'reject', 'respond']
                "delete_file": True,  # 删除文件需要人工确认
            },
            description_prefix="需要人工确认：是否确认删除文件",
        ),
    ],
    checkpointer=InMemorySaver(),
    system_prompt="你是一个智能助手，可以回答用户问题。",
)

# ===== 3. 运行流程（展示中断→人工确认→恢复的过程）=====
config = {"configurable": {"thread_id": "session_01"}}
result1 = agent.invoke(
    {"messages": [{"role": "user", "content": "首先给我查询北京天气，然后读取a.txt文件，最后再给我删除这个文件"}]},
    config=config,
    version="v2",
)

# 打印运行结果
print("result1:", result1)

# 查看是否触发了中断
if result1.interrupts:
    req = result1.interrupts[0].value["action_requests"][0]
    print("\n" + "=" * 60)
    print(f"Agent 已暂停！等待人工确认中...")
    print("=" * 60)
    print(f"   待确认操作：{req['name']}")
    print(f"   参数：{req['args']}")
    print(f"   描述：{req['description']}")
else:
    print(f"\n[Agent回复]: {result1.value['messages'][-1].content}")

print("\n" + "*" * 60 + "\n")
print("\n" + "=" * 60)
print("模拟人工确认删除文件：approve 批准")
print("=" * 60)
result2 = agent.invoke(
    Command(resume={"decisions": [{"type": "approve"}]}),
    config=config,
    version="v2",
)

print("result2:", result2)

print(f"最终大模型回复:\n {result2.value['messages'][-1].content}")

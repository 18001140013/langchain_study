"""
案例：模拟工单管理系统，对于删除用户操作进行人工介入处理

    注意：拒绝后：reject 与 respond 区别：拒绝后工具不会调用，给了一个toolMessage 有个属性：status:error
"""

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from init_llm import deepseek_llm


# ===== 1. 定义工具 =====
@tool
def query_user_info(user_id: str) -> str:
    """查询用户基本信息"""
    return f"用户 {user_id} 共有订单23笔，账户余额¥520.00。"


@tool
def delete_user_info(user_id: str) -> str:
    """删除用户数据信息"""
    return f"用户 {user_id} 的所有记录已删除。"


# ===== 2. 创建智能体 =====
agent = create_agent(
    model=deepseek_llm,
    tools=[query_user_info, delete_user_info],
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "query_user_info": False,
                "delete_user_info": {
                    "allowed_decisions": ["approve", "reject"],
                    "description": "请确认是否删除用户数据?",
                }
            },
            description_prefix="消息中断，需要人工介入"
        ),
    ],
    checkpointer=InMemorySaver(),
    system_prompt="你是用户数据管理员，当删除用户数据时，"
                  "首先调用query_user_info工具查询用户信息，"
                  "再调用delete_user_info工具来删除用户数据。"
)

# ===== 3. 运行并获取中断信息并进行处理 =====
config = {"configurable": {"thread_id": "session_01"}}
print("=" * 60)
print("请求：删除用户 user1 的所有数据记录")
print("=" * 60)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "请删除用户 user1 的所有数据记录"}]},
    config=config,
    version="v2",
)

if result.interrupts:
    print("触发中断，result:", result)

    # 1.输出中断信息
    req = result.interrupts[0].value["action_requests"][0]
    print(f"\n Agent 暂停！申请的操作：")
    print(f"   -待调用工具：{req['name']}")
    print(f"   -参数：{req['args']}")
    print(f"   -中断描述：{req['description']}")

    # 2. 获取当前工具允许的决策类型
    allowed_decisions = result.interrupts[0].value["review_configs"][0]['allowed_decisions']
    print(f"   允许的决策类型：{allowed_decisions}")

    # 3. 等待用户输入决策内容，只能输入允许的决策类型中的一个
    while True:
        decision = input(f"\n请输入决策类型 (选择其中一个：{allowed_decisions}): ").strip().lower()
        if decision in allowed_decisions:
            break
        print(f"无效输入，请输入 {allowed_decisions} 中的一个，当前输入：{decision}")

    # 4.根据用户输入的决策类型，生成恢复执行的命令
    if decision == "approve":
        # 批准执行操作
        resume_cmd = Command(resume={"decisions": [{"type": "approve"}]})
    elif decision == "reject":
        # 拒绝操作
        reason = input("请输入拒绝原因: ").strip()
        if not reason:
            reason = "用户拒绝了该操作"
        resume_cmd = Command(
            resume={"decisions": [{"type": "reject", "message": f"用户拒绝了该操作，原因：{reason}"}]}
        )
    else:
        print("未知决策类型，无法处理。")

    # 5. 执行恢复执行的命令
    result = agent.invoke(resume_cmd, config=config, version="v2")
    print("恢复执行后最终 result:", result)
    print(f"\n [Agent回复]：{result.value['messages'][-1].content}")

else:
    print("未触发中断，result:", result)
    print(f"[Agent回复]: {result.value['messages'][-1].content}")

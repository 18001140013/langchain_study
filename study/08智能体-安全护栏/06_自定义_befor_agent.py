"""
案例：社区论坛内容输入过滤
功能：使用 @before_agent 在模型处理前拦截包含违禁词的请求
"""
from typing import Any
from langchain.agents import create_agent
from langchain.agents.middleware import before_agent, AgentState, hook_config
from langchain.tools import tool
from langgraph.runtime import Runtime

from init_llm import deepseek_llm


# ========== 1. 违禁关键词列表 ==========
BANNED_KEYWORDS = ["暴力", "枪支", "毒品", "色情", "赌博"]


# ========== 2. 定义 Before Agent 守卫 ==========

@before_agent(can_jump_to=["end"])
# @before_agent()/
def content_input_filter(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """
    输入内容过滤器（确定性守卫）
    在模型处理之前检查用户输入是否包含违禁关键词
    如果命中关键词，直接阻断并返回提示，不执行后续处理
    """
    # print("state",state)

    first_message = state["messages"][-1]

    content = first_message.content

    for keyword in BANNED_KEYWORDS:
        if keyword in content:
            print(f"检测到违禁词[{keyword}]，已拦截请求!")
            return {
                "messages": [{
                    "role": "assistant",
                    "content": f"您的输入包含违禁内容[{keyword}]，请修改后重新提交。"
                }],
                "jump_to": "end"      # 跳过后续所有处理步骤
            }

    return None


# ========== 3. 定义工具 ==========

@tool
def publish_post(topic: str) -> str:
    """根据主题发布帖子"""
    return f"已发布【{topic}】的帖子。"


# ========== 4. 创建带输入守卫的智能体 ==========

agent = create_agent(
    model=deepseek_llm,
    tools=[publish_post],
    middleware=[content_input_filter],
    system_prompt="你是一个社区论坛内容助手，可以生成对应主题的帖子并发布"
)


# ========== 5. 测试 ==========
# 测试被拦截的请求
response1 = agent.invoke({
    "messages": [{"role": "user", "content": "帮我写一篇50字关于暴力美学的帖子并发布"}]
})
print("response1",response1)
# 被拦截的请求
print(f" {response1['messages'][-1].content}")

print()

# 测试正常放行的请求
response2 = agent.invoke({
    "messages": [{"role": "user", "content": "帮我写一篇50字关于AI技术的帖子并发布"}]
})
print("response2",response2)
# 正常放行的请求
print(f" {response2['messages'][-1].content}")

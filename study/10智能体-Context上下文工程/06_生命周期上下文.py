"""
生命周期上下文控制的是Agent循环中"步骤之间的行为"——在模型调用前做什么、工具执行后做什么、以及何时触发额外的处理逻辑。中间件是实现生命周期上下文的核心机制。

对话摘要（Summarization）是最经典的生命周期上下文场景。当对话历史过长时，自动将早期消息压缩为摘要，既能节省Token成本，又能让模型保持对全局对话的理解。

使用示例伪代码如下：
"""

# ... ...
# 内置的 SummarizationMiddleware 自动处理对话摘要
# agent = create_agent(
#     model="gpt-4o",
#     tools=[],
#     middleware=[
#         SummarizationMiddleware(
#             model="gpt-4o-mini",           # 使用更便宜的模型做摘要
#             trigger={"tokens": 4000},       # 对话总 token 超过 4000 时触发
#             keep={"messages": 20},          # 保留最近 20 条消息不变
#         ),
#     ],
#     system_prompt="你是一个客服助手。",
# )
# ... ...

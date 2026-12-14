"""
工具可以从 State、Store 和 Runtime Context 中读取信息，还能通过 Command 对象将执行结果写入 State（短期记忆）或 Store（长期记忆）。

工具中读取context、读写state&store示例伪代码如下：

以下伪代码注意如下几点：

1. Command(update={...})是LangGraph中更新State的标准方式。工具返回Command而非纯文本时，LangGraph会将update字典合并到当前State中。
2. Store的put操作是跨会话持久化的——即使对话结束、下次用户再发起新的对话，之前保存的偏好数据仍然可以通过store.get取出。
"""

# 一个工具，展示三种数据源的读写
# @tool
# def my_tool(
#         runtime: ToolRuntime[Context],
# ) -> Command:
#     """演示：在单个工具中同时访问 Runtime Context、State 和 Store。"""

# ① 读取 Runtime Context —— 静态配置，调用时注入
# user_id = runtime.context.user_id  # 读
# db = runtime.context.db_connection  # 读
# context 是只读的，不能写

# ② 读取/写入 State —— 短期记忆，会话内有效
# previous_action = runtime.state.get("last_action", "无")  # 读
# 通过 Command 写入 State
# return Command(update={
#     "last_action": f"用户 {user_id} 在 {db} 上执行了操作",  # 写
#     "notification_flag": True,  # 写
# })

# ③ 读取/写入 Store —— 长期记忆，跨会话持久化
# if runtime.store:
#     old = runtime.store.get(("user_prefs",), user_id)  # 读
#     runtime.store.put(("user_prefs",), user_id, {"lang": "zh"})  # 写

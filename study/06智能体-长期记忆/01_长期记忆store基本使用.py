"""长期记忆-内存方式：InMemoryStore
    命名空间：（a,b,c）元组字符串 类似一个目录
    put(命名空间，key,value) // 增加一条内容进去
    get(命名空间，key) // 获取命名空间下指定key的内容
    search(命名空间) // 搜索一个命名空间下数据
"""
from langgraph.store.memory import InMemoryStore

# 初始化一个内存存储store
store = InMemoryStore()

# 定义命名空间：通常包含用户ID和上下文
namespace = ("user1", "preferences")

# 写入一个记忆
store.put(
    namespace,
    "fruit",  # 键
    {"likes": ["苹果", "香蕉"], "dislikes": ["橙子"]}  # 值 (JSON文档)
)

print("=== 读取 fruit 记忆 ===")
# 读取记忆
memory = store.get(namespace, "fruit")
print(memory)

# 写入另一个记忆
store.put(
    namespace,
    "chat",  # 键
    {"language": "中文", "emotion": "高兴"}  # 值 (JSON文档)
)
print("=== 读取 chat 记忆 ===")
# 读取记忆
memory = store.get(namespace, "chat")
print(memory)

print("=== 搜索所有记忆 ===")
# 搜索所有记忆
memories = store.search(namespace)
print(memories)

# 更新记忆
store.put(
    namespace,
    "fruit",  # 键
    {"likes": ["橘子", "葡萄"], "dislikes": ["草莓"]}  # 值 (JSON文档)
)

print("=== 读取更新后的 fruit 记忆 ===")
# 读取更新后的记忆
memory = store.get(namespace, "fruit")
print(memory)

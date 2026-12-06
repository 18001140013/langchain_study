"""短期记忆-数据库方式

在生产环境中，推荐使用数据库支持的Checkpointer，以确保数据的持久化和多实例部署的支持。
如下案例中使用mysql数据库来存储短期记忆，完成此案例需要提前安装好mysql数据库（默认已经安装mysql8），
并且进行数据库创建和安装必要python依赖，具体如下：

# 进入mysql navicate客户端，创建mysql数据库langchain_db
create database langchain_db;

# 安装必要依赖
conda activate langchain_v1.2
python -m pip install langgraph-checkpoint-mysql==3.0.0 pymysql==1.1.2 cryptography==46.0.3

"""
from langchain.agents import create_agent
from langchain_core.tools import tool

from init_llm import deepseek_llm
from langgraph.checkpoint.mysql.pymysql import PyMySQLSaver


# 工具：获取用户信息
@tool
def get_user_info(name: str) -> str:
    """
    根据姓名查询用户信息
    Args:
        name (str): 要查询的用户姓名
    Returns:
        str: 包含用户信息的字符串
    """
    user_db = {
        "张三": {"age": 28, "hobby": "旅游、滑雪、喝茶"},
        "李四": {"age": 32, "hobby": "编程、阅读、电影"}
    }
    info = user_db.get(name, {"age": "未知", "hobby": "未知"})
    return f"姓名: {name}, 年龄: {info['age']}岁, 爱好: {info['hobby']}"


# 配置 MySQL 连接
DB_URI = "mysql+pymysql://root:root@localhost:3306/langgraph_db?charset=utf8mb4"

# 生产环境配置
with PyMySQLSaver.from_conn_string(DB_URI) as checkpointer:
    # 自动创建数据库表（首次运行）
    checkpointer.setup()

    # 创建生产环境可用的智能体
    agent = create_agent(
        model=deepseek_llm,
        tools=[get_user_info],
        checkpointer=checkpointer
    )

    # 配置会话
    config = {"configurable": {"thread_id": "user_001"}}

    # 先获取状态看看
    print(agent.get_state(config))

    # 模拟用户对话
    agent.invoke({
        "messages": [{"role": "user", "content": "我是用户张三"}]
    }, config)

    # 后续对话中智能体会记住用户信息
    response = agent.invoke({
        "messages": [{"role": "user", "content": "我是谁？"}]
    }, config)

    print(f"AI响应: {response['messages'][-1].content}")

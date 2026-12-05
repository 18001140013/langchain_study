"""
短记忆： state - 共享于一个session会话中的多轮对话

ToolRuntime 可以获取到：state、store、context
    context:上下文。可以拿到信息后放于state中。
    state:所有对话消息存放对象，短期记忆参数也存于此对象中。
    store:状态存储，长期记忆。

注意：
1.AgentState = Response = StateSnapshot 三者信息都是同步的。
2.@after_model 中可以使用 state 来更新状态。先获取当前状态，再return更新状态。
3.给到模型的数据与模型返回的数据 在多轮对话下不断叠加的。
4.每轮对话都要带上config
5.短记忆用途：可以将4对话的结果 传给8对话的工具使用。多个工具之间可以共享state。
"""
from typing import Dict, Any, Union

from langchain.agents import create_agent, AgentState
from langchain.agents.middleware import after_model
from langchain.agents.structured_output import ToolStrategy
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolRuntime
from langgraph.runtime import Runtime
from pydantic import BaseModel

from init_llm import deepseek_llm


# 上下文对象
class UserInfo(BaseModel):
    name: str
    level: int


# 状态对象
class ProductInfo(AgentState):
    product_name: str
    product_id: str


# 定义Agent格式化返回结构
class OrderQueryResult(BaseModel):
    """订单查询响应结构"""
    order_id: str  # 订单ID
    product_name: str  # 订单中商品名称
    price: float  # 订单金额
    status: str  # 订单状态


# 定义Agent格式化返回结构
class InventoryQueryResult(BaseModel):
    """库存查询响应结构"""
    product_name: str  # 商品名称
    stock_quantity: int  # 库存数量


# 模拟数据库数据
MOCK_DATABASE = {
    "orders": {
        "order_001": OrderQueryResult(order_id="order_001", product_name="华为手机", price=1999.00, status="已发货"),
        "order_002": OrderQueryResult(order_id="order_002", product_name="苹果电脑", price=2999.00, status="待发货"),
        "order_003": OrderQueryResult(order_id="order_003", product_name="三星显示器", price=3999.00, status="已签收"),

    },
    "inventory": {
        "华为手机": InventoryQueryResult(product_name="华为手机", stock_quantity=50),
        "苹果电脑": InventoryQueryResult(product_name="苹果电脑", stock_quantity=20),
        "三星显示器": InventoryQueryResult(product_name="三星显示器", stock_quantity=30)
    }
}


@tool
def get_order_info(order_id: str, runtime: ToolRuntime[UserInfo, ProductInfo]) -> OrderQueryResult:
    """
    获取订单信息 根据订单id
    Args
        order_id: 订单id
         runtime: LangChain运行时对象，用于访问状态和上下文。
                               这是一个“隐藏参数”，LLM不会直接看到，但工具函数可以使用。
    Return:
         str:返回一个订单信息
    """
    order = MOCK_DATABASE['orders'].get(order_id)
    if order:
        return order
    else:
        raise ValueError("订单不存在")


@tool
def get_product_inventory(runtime: ToolRuntime[UserInfo, ProductInfo]) -> InventoryQueryResult:
    """
    获取商品库存
    Args
        runtime: LangChain运行时对象，用于访问状态和上下文。
    Returns:
        int:商品库存
    """

    # runtime可以获取到：state、store、context
    print("runtime:", runtime)
    # 从 runtime中获取商品名称
    product_name = runtime.state["product_name"]

    product = MOCK_DATABASE['inventory'].get(product_name)
    if product:
        return product
    else:
        raise ValueError("商品不存在")


@after_model
def set_agent_state(state: ProductInfo, runtime: Runtime) -> Dict[str, Any] | None:
    """
    这里可以去设置｜修改状态值
    :param state:
    :param runtime: <class 'langgraph.runtime.Runtime'>
        Runtime对象，用于访问状态store和上下文context
    :return:
    """
    # 如果state中没有结构化响应，直接返回None
    if "structured_response" not in state:
        return None

    print("AgentState:", type(AgentState))  # <class 'typing_extensions._TypedDictMeta'>
    # print('------' * 30)
    # print(state)

    structured_response = state['structured_response']  # 获取AI大模型结构化输出结果

    # 解析模型输出，如果是订单查询结果，返回商品名称，否则返回None
    if isinstance(structured_response, OrderQueryResult):
        product_name = structured_response.product_name
        return {"product_name": product_name}
    else:
        return None


agent = create_agent(model=deepseek_llm,
                     tools=[get_order_info, get_product_inventory],
                     middleware=[set_agent_state],  # 中间件中修改内存值
                     checkpointer=InMemorySaver(),  # 设置缓存的类型，也可以是db等
                     context_schema=UserInfo,  # 3种结构：dict类型、pydantic类型、dataclass类型
                     state_schema=ProductInfo,  # 指定内存对象类型
                     response_format=ToolStrategy(Union[OrderQueryResult, InventoryQueryResult]),  # Agent格式化返回结构
                     )

# 绑定session_id
config = {"configurable": {"thread_id": "session_123"}}

# 1
response1 = agent.invoke(input=
# 调用 Agent时，传入自定义状态
{
    "messages": [{"role": "user", "content": "查询order_001订单信息"}],
    "product_id": "order_003",
    "product_name": "三星显示器",
},
    config=config)
print('------' * 30)
print(response1['structured_response'])

# 2
response2 = agent.invoke(input={"messages": [{"role": "user", "content": "目前库存多少?"}]}, config=config)
print('------' * 30)
print(response2['structured_response'])

# 状态存储
final_state = agent.get_state(config=config)  # 对象StateSnapshot
print('------' * 30)
print("最终状态值 product_name 状态:", final_state.values["product_name"])
print("最终状态值 product_id 状态:", final_state.values["product_id"])

# 多有对话遍历
# for message in response2['messages']:
#     message.pretty_print()

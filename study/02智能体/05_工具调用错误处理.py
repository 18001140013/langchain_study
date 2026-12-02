"""使用中间件 @wrap_tool_call 处理工具异常的处理
    在模型返回消息后，执行所有工具时，拦截调用，处理异常
    处理的异常需要返回：ToolMessage(content,tool_call_id)
"""
from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call
from langchain.messages import ToolMessage
from langchain_core.tools import tool
import requests

from init_llm import deepseek_llm


# 定义可能失败的工具：股票查询工具
@tool
def get_stock_price(symbol: str) -> str:
    """
    获取指定股票代码的当前价格
    Arg:
        symbol: 股票代码（例如：TCEHY）
    Returns:
        股票当前价格（例如："股票 TCEHY 当前价格为 123.45"）
    """
    print(f"=====调用股票查询工具: {symbol}")
    try:
        # 模拟可能失败的API调用
        response = requests.get(f"https://api.example.com/stocks/{symbol}", timeout=1)
        return f"股票 {symbol} 当前价格为 {response['price']}"
    except requests.exceptions.RequestException as e:
        print(f"=====查询股票数据失败: {str(e)}")
        raise Exception(f"查询股票数据失败: {str(e)}")


# 自定义错误处理中间件
@wrap_tool_call
def handle_tool_errors(request, handler):
    """处理工具执行错误的自定义中间件"""
    print(f"=====调用处理错误handle: {request}")
    try:
        return handler(request)
    except Exception as e:
        print(f"=====工具执行错误: {str(e)}")
        # 返回结构化的错误信息给模型
        return ToolMessage(
            content=f"工具执行错误：{str(e)}。请检查股票代码是否正确或稍后重试。",  # 错误信息
            tool_call_id=request.tool_call["id"]  # 从请求中获取工具调用ID
        )


# 创建智能体并注册错误处理中间件
agent = create_agent(
    model=deepseek_llm,
    tools=[get_stock_price],
    middleware=[handle_tool_errors],
    system_prompt="你是一个股票查询助手，可以帮助用户查询股票价格信息。"
)

# 调用智能体
response = agent.invoke({"messages": [{"role": "user", "content": "查询股票 TCEHY 的当前价格"}]})
print(f"=====调用智能体响应: {response}")
print(response["messages"][-1].content)

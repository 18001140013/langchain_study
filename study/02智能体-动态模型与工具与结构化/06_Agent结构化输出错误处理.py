"""结构化输出：ToolStrategy 错误处理 handler_error
    注意：ToolStrategy 中的 schema 只能设置一个结构，不然会报错
    报错参数 handle_errors：
        1 默认为true, 自动捕捉所有异常错误，会进行重试
        2 False, 关闭自动重试机制，任何异常都会直接抛出，会中断程序运行。
        3 自定义字符串 捕获所有异常，但使用开发者预设的固定字符串作为错误消息。适用于需要统一、友好的用户提示，或进行特定业务引导的场景。
        4 ExceptionType 指定异常捕捉，其他异常直接抛出。适用于需要精准控制，只对特定错误进行重试的场景。会进行重试
        5 handle_errors=callable 灵活性最高的方式。使用开发者自定义的函数来处理异常，可根据不同的异常类型返回差异化的提示信息。适用于需要复杂、精细化错误处理的场景。
"""
from init_llm import deepseek_llm
from pydantic import BaseModel, Field
from typing import Union
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy


class ContactInfo(BaseModel):
    """个人联系信息"""
    name: str = Field(description="姓名")
    email: str = Field(description="电子邮箱")


class EventDetails(BaseModel):
    """活动详情"""
    event_name: str = Field(description="活动名称")
    date: str = Field(description="活动日期")


agent = create_agent(
    model=deepseek_llm,
    tools=[],
    response_format=ToolStrategy(
        Union[ContactInfo, EventDetails],
        tool_message_content="提取完成！",
        # handle_errors=False
        handle_errors="请检查输入数据"
    )
)

result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": f"请提取以下文本中内容：姓名：张三，电子邮箱：zhangsan@example.com，活动名称：公司年会，活动日期：2024-08-15"
    }]
})

print(result)

for msg in result["messages"]:
    msg.pretty_print()

report_data = result["structured_response"]
print(report_data)

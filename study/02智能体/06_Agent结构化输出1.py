""" 结构化输出 pydantic：一次对话结果返回内容：自然语言响应，可指定期望的结构化格式。
    格式转换原理：框架会将scheme传给模型（原理：@tool：StructResponseInfo ），模型会推理参数并调用此工具
    1 create_agent(response_format=设置schema)
    2 schema可以为4种策略：
        provider_strategy 模型提供商原生结构化输出功能实现 国内都不行
        tool_strategy 使用工具实现
        type 模型自动选择，提供商提供给了就用provider 反之用 tool
        None 不格式化
    3 tool_strategy 有4种类型：
        -pydantic-basemodel
        -dataclass
        -typedict
        -jsonschema
    4 ToolStrategy(tool_message_content='成功') // 这个属性内容会替代推理结果内容 优势：自然语言替代原始消息、节省令牌消耗

    注意：
    Pydantic类型的Schema支持数据验证，是优先推荐使用的方式。
"""
import json

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain_core.messages import SystemMessage
from pydantic import BaseModel, Field, field_validator

from init_llm import deepseek_llm


# pydantic类型 定义输出结构
class StructResponseInfo(BaseModel):
    name: str = Field(default=None, description='姓名')
    age: int = Field(default=None, description='年龄')

    @field_validator('name')
    def field_name_validator(cls, v):
        return f'名字：{v}'


llm_agent = create_agent(
    model=deepseek_llm,
    system_prompt=SystemMessage(content='您可以分析提取人名、年龄，年龄可能需要计算'),
    response_format=ToolStrategy(schema=StructResponseInfo, tool_message_content='数据已提取成功！'),
)

response = llm_agent.invoke({'messages': [{'role': 'user', 'content': '帮我提取人名、年龄：华子1993年出生来自北京'}]})
print(response)
print(response['messages'][-1].pretty_print())
print(response['structured_response'])  # 结果为：name、age 2个字段

print(json.dumps({'name': '华子', 'age': '1993年出生'}, ensure_ascii=False))

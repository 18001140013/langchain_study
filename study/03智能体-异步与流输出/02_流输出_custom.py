"""stream流输出
    stream_mode = custom :
    开发者通过get_stream_writer在工具或节点内部自定义发送的数据，
    用于输出业务逻辑相关的进度信息（如“已处理10/100条记录”）、自定义日志或指标。
"""
import time

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.config import get_stream_writer

from init_llm import deepseek_llm, qwen_llm_local


@tool
def generate_sales_report() -> str:
    """生成销售报告"""
    writer = get_stream_writer()

    writer({"type": "生成销售报告", "message": "开始生成销售报告"})

    # 模拟数据处理
    for i in range(1, 4):
        time.sleep(0.5)
        writer({"type": "生成销售报告", "message": f"生成销售报告进度百分比：{i * 25}%"})

    writer({"type": "生成销售报告", "message": "报告生成完成"})

    return f"销售报告：总收入150万元，同比增长12%"


@tool
def generate_inventory_report() -> str:
    """生成库存报告"""
    writer = get_stream_writer()
    writer("开始库存分析...")
    time.sleep(0.5)
    writer("检查当前库存量...")
    time.sleep(0.5)
    writer("生成库存报告...")

    return "当前库存量为10000件，库存充足，无异常"


# 创建报告生成代理
reporting_agent = create_agent(
    model=qwen_llm_local,
    tools=[generate_sales_report, generate_inventory_report]
)

for chunk in reporting_agent.stream(
        {"messages": [{"role": "user", "content": "生成销售报告和库存报告"}]},
        # stream_mode="custom" # 这种只会输出工具内容
        stream_mode=['custom','updates'] # 工具+模型
):
    print(chunk)
    print("-" * 50)

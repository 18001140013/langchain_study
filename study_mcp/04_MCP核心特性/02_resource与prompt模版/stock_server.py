import json
from fastmcp import FastMCP
from mcp.server.fastmcp import Context

mcp = FastMCP("股票分析系统")

STOCK_DATA = {
    "AAPL": {"name": "苹果", "price": 198.5},
    "TSLA": {"name": "特斯拉", "price": 245.8},
    "000001": {"name": "平安银行", "price": 12.35},
}

# ===================== Tools =====================

@mcp.tool()
def search_stock(keyword: str) -> str:
    """搜索股票，支持股票代码或名称模糊匹配"""
    results = []
    for code, info in STOCK_DATA.items():
        if keyword.upper() in code.upper() or keyword in info["name"]:
            results.append(f"{code}（{info['name']}）")
    if not results:
        return f"未找到与 '{keyword}' 相关的股票"
    return "找到以下股票：" + "、".join(results)


@mcp.tool()
def get_quote(symbol: str) -> str:
    """获取指定股票的实时行情"""
    stock = STOCK_DATA.get(symbol.upper())
    if not stock:
        return json.dumps({"error": f"未找到 {symbol}"}, ensure_ascii=False)
    return json.dumps(stock, ensure_ascii=False)


# ===================== Resources =====================
# 作用：提供给 Agent 的背景知识，注入 System Prompt
@mcp.resource("research://methodology", mime_type="text/markdown",description="公司标准的股票分析方法论")
def get_methodology() -> str:
    """公司标准的股票分析方法论文档"""
    return """
        ## 股票分析框架
        1. **基本面分析**：查看公司营收、利润，判断估值是否合理
        2. **技术面分析**：查看近期价格走势和涨跌幅
        3. **行业对比**：与同行业竞争对手比较估值水平
        4. **综合评级**：给出买入/持有/卖出评级，附理由
        """


@mcp.resource("market://overview", mime_type="application/json",description="当前市场热门板块概况")
def get_market_overview() -> str:
    """当前市场热门板块数据"""
    return json.dumps([
        {"sector": "人工智能", "change": "+3.2%", "hot_stocks": ["NVDA", "AMD"]},
        {"sector": "新能源汽车", "change": "+1.8%", "hot_stocks": ["TSLA", "BYD"]},
        {"sector": "金融", "change": "+0.5%", "hot_stocks": ["000001", "601398"]},
    ], ensure_ascii=False)


# ===================== Prompts =====================
# 作用：Agent 输出报告时的格式模板
@mcp.prompt
def analysis_report(stock_name: str) -> str:
    """为指定股票生成分析报告模板"""
    return (
        f"请对 {stock_name} 进行投资分析，输出格式如下：\n"
        "---------------\n"
        f"【{stock_name} 投资分析报告】\n"
        "一、基本面分析\n"
        "二、技术面分析\n"
        "三、行业对比\n"
        "四、综合评级\n"
        "---------------\n"
    )


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8000
    )

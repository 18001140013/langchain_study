"""
在 localhost:8000/mcp 启动一个 Web 服务
"""
from fastmcp import FastMCP

# 创建一个 MCP 服务, 服务名称为 "Weather"
mcp = FastMCP("Weather")


@mcp.tool()
async def get_weather(location: str) -> str:
    """获取指定城市的天气信息"""
    # 实际项目中应调用外部天气 API
    weather_data = {
        "北京": "晴，22~28°C，北风3级",
        "上海": "多云，25~30°C，东南风2级",
        "深圳": "阵雨，26~31°C，南风4级",
    }
    return weather_data.get(location, f"暂未找到 {location} 的天气数据")


if __name__ == "__main__":
    # 以 streamable-http 模式启动，监听 8000 端口
    mcp.run(transport="streamable-http")

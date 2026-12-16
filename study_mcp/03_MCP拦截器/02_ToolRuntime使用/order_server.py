"""
订单服务 MCP Server
提供订单查询和退款工具，工具接受 caller_id 参数（由客户端拦截器自动注入）
"""
from fastmcp import FastMCP

mcp = FastMCP("OrderService")

ORDERS = {
    "ORD-001": {"product": "无线耳机", "status": "已签收", "amount": 299.0},
    "ORD-002": {"product": "机械键盘", "status": "待发货", "amount": 599.0},
    "ORD-003": {"product": "显示器", "status": "已完成", "amount": 1299.0},
}


@mcp.tool()
async def query_order(order_id: str, caller_id: str = "") -> str:
    """查询指定订单的详细信息。caller_id 由系统自动注入。"""
    order = ORDERS.get(order_id)
    if not order:
        return f"错误：未找到订单 {order_id}"
    return (
        f"订单 {order_id}：商品={order['product']}，"
        f"状态={order['status']}，金额={order['amount']}元"
        f"（操作人: {caller_id}）"
    )


@mcp.tool()
async def submit_refund(order_id: str, reason: str, caller_id: str = "") -> str:
    """提交退款申请。caller_id 由系统自动注入。"""
    order = ORDERS.get(order_id)
    if not order:
        return f"错误：未找到订单 {order_id}"
    if order["status"] == "已签收":
        return f"错误：订单 {order_id} 当前状态为'{order['status']}'，无法退款"
    return (
        f"退款申请已提交：{order_id}（{order['product']}），"
        f"原因：{reason}，退款金额：{order['amount']}元"
        f"（操作人: {caller_id}）"
    )


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8000
    )

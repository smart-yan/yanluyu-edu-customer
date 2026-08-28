"""订单/退费查询 Action：查询当前用户的教育订单（含退费摘要）。"""
from typing import Any

from atguigu.domain.state import DialogueState
from atguigu.infrastructure import edu_client
from atguigu.task.action.base import Action, ActionResult

_ORDER_STATUS_NAMES = {
    "pending": "待支付",
    "paid": "已支付",
    "completed": "已完成",
    "cancelled": "已取消",
    "partial_refunded": "部分退款",
    "refunded": "已退款",
}


class ActionLookupOrder(Action):
    name = "action_lookup_order"

    async def run(self, action_kwargs: dict[str, Any], state: DialogueState) -> ActionResult:
        user_id = state.sender_id
        order_number = state.active_task.slots.get("order_number")

        if order_number:
            status, summary = await self._lookup_order_detail(user_id, order_number)
        else:
            status, summary = await self._lookup_order_list(user_id)

        return ActionResult(updated_slots={
            "order_status": status or "未知",
            "order_summary": summary or "暂时无法查到该订单信息，请稍后再试。",
        })

    async def _lookup_order_detail(self, user_id: str, order_number: str) -> tuple[str, str]:
        # 优先当作订单 ID（数字）查询详情
        detail = await edu_client.get_order_detail(user_id, order_number)
        if detail is None and not order_number.isdigit():
            # 非数字则可能是业务单号，回退到列表匹配
            detail = await self._find_by_order_no(user_id, order_number)

        if detail is None:
            return "未知", ""

        status = _ORDER_STATUS_NAMES.get(detail.get("orderStatusCode"), detail.get("orderStatusCode"))
        refund = detail.get("refundSummary") or {}
        parts = [
            f"订单 {detail.get('orderNo', order_number)} 当前状态：{status}。",
            f"订单金额 ¥{detail.get('payableAmount', 0)}，已支付 ¥{detail.get('paidAmount', 0) or 0}。",
        ]
        if refund.get("refundRequestCount"):
            parts.append(f"退费记录：已申请 {refund.get('refundRequestCount')} 次，退费金额 ¥{refund.get('refundAmount', 0) or 0}。")
        return status, "".join(parts)

    async def _find_by_order_no(self, user_id: str, order_no: str) -> dict | None:
        orders = await edu_client.list_orders(user_id)
        if not orders:
            return None
        for order in orders:
            if str(order.get("orderNo")) == str(order_no):
                # 列表项字段较简，直接构造详情所需结构
                return {
                    "orderNo": order.get("orderNo"),
                    "orderStatusCode": order.get("orderStatusCode"),
                    "payableAmount": order.get("payableAmount"),
                    "paidAmount": order.get("paidAmount"),
                    "refundSummary": {},
                }
        return None

    async def _lookup_order_list(self, user_id: str) -> tuple[str, str]:
        orders = await edu_client.list_orders(user_id)
        if not orders:
            return "未知", "你目前还没有教育订单。"

        lines = ["你最近的订单："]
        for order in orders[:10]:
            status = _ORDER_STATUS_NAMES.get(order.get("orderStatusCode"), order.get("orderStatusCode"))
            lines.append(
                f"  - 订单 {order.get('orderNo', order.get('orderId'))}：{status}，"
                f"应付 ¥{order.get('payableAmount', 0)}（订单ID {order.get('orderId')}）"
            )
        return "未知", "\n".join(lines)

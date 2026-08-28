"""
教育中台（edu-data）HTTP 访问封装。

统一处理：
1. 中台地址前缀（settings.edu_api_base_url）
2. 身份透传（X-User-Id 头，值来自 sender_id，对应 edu-data 的 sys_user.id）
3. 响应解析（edu-data 统一返回 {code, message, data}，code==0 表示成功）
"""
from typing import Any
from urllib.parse import urlencode

from atguigu.config.settings import settings
from atguigu.infrastructure import http_client


def _base_url() -> str:
    return settings.edu_api_base_url.rstrip("/")


def _headers(user_id: str | None) -> dict[str, str]:
    headers: dict[str, str] = {}
    if user_id:
        headers["X-User-Id"] = str(user_id)
    return headers


def _extract_data(result: dict | None) -> Any:
    """从 edu-data 统一响应中取出 data；code != 0 或异常时返回 None。"""
    if isinstance(result, dict) and result.get("code") == 0:
        return result.get("data")
    return None


async def _get(path: str, user_id: str | None = None, params: dict | None = None) -> Any:
    url = f"{_base_url()}{path}"
    if params:
        url = f"{url}?{urlencode(params)}"
    try:
        response = await http_client.http_client.get(url, headers=_headers(user_id))
        return _extract_data(response.json())
    except Exception:
        return None


async def list_series(keyword: str | None = None) -> list[dict] | None:
    """课程系列列表（可按名称关键字搜索）。"""
    params = {"pageSize": 20}
    if keyword:
        params["keyword"] = keyword
    data = await _get("/series", params=params)
    return data.get("list") if isinstance(data, dict) else None


async def get_series_detail(series_id: str) -> dict | None:
    """课程系列详情。"""
    data = await _get(f"/series/{series_id}")
    return data if isinstance(data, dict) else None


async def list_series_cohorts(series_id: str) -> list[dict] | None:
    """某个课程系列下的可报班次列表（data 为数组）。"""
    data = await _get(f"/series/{series_id}/cohorts")
    return data if isinstance(data, list) else None


async def list_my_cohorts(user_id: str) -> list[dict] | None:
    """当前用户已报名的班次列表。"""
    data = await _get("/me/cohorts", user_id=user_id, params={"pageSize": 20})
    return data.get("list") if isinstance(data, dict) else None


async def get_learning_summary(user_id: str) -> dict | None:
    """当前用户的学习汇总（进行中/已完成/退课数、最近学习记录）。"""
    data = await _get("/me/learning-summary", user_id=user_id)
    return data if isinstance(data, dict) else None


async def get_my_cohort_progress(user_id: str, cohort_id: str) -> dict | None:
    """当前用户在某个班次的学习进度（考勤/视频/作业/考试）。"""
    data = await _get(f"/me/cohorts/{cohort_id}/progress", user_id=user_id)
    return data if isinstance(data, dict) else None


async def list_orders(user_id: str) -> list[dict] | None:
    """当前用户的订单列表。"""
    data = await _get("/orders", user_id=user_id, params={"pageSize": 20})
    return data.get("list") if isinstance(data, dict) else None


async def get_order_detail(user_id: str, order_id: str) -> dict | None:
    """订单详情（含支付与退费摘要）。"""
    data = await _get(f"/orders/{order_id}", user_id=user_id)
    return data if isinstance(data, dict) else None

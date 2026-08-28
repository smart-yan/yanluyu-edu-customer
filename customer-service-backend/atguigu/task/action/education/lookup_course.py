"""课程/班次查询 Action：查询教育中台的课程系列与可报班次。"""
from typing import Any

from atguigu.domain.state import DialogueState
from atguigu.infrastructure import edu_client
from atguigu.task.action.base import Action, ActionResult

_DELIVERY_MODE_NAMES = {
    "online_live": "线上直播",
    "online_recorded": "线上录播",
    "offline_face_to_face": "线下面授",
}


class ActionLookupCourse(Action):
    name = "action_lookup_course"

    async def run(self, action_kwargs: dict[str, Any], state: DialogueState) -> ActionResult:
        slots = state.active_task.slots
        series_id = slots.get("series_id")
        keyword = slots.get("course_keyword")

        if series_id:
            summary = await self._lookup_series_detail(series_id)
        else:
            summary = await self._lookup_series_list(keyword)

        if not summary:
            summary = "暂时没有查到相关课程，你可以换个关键词再试试。"

        return ActionResult(updated_slots={"course_summary": summary})

    async def _lookup_series_detail(self, series_id: str) -> str | None:
        detail = await edu_client.get_series_detail(series_id)
        if detail is None:
            return None

        lines = [f"《{detail.get('seriesName', '课程')}》"]
        if detail.get("description"):
            lines.append(f"简介：{detail['description']}")
        mode = _DELIVERY_MODE_NAMES.get(detail.get("deliveryModeCode"), detail.get("deliveryModeCode"))
        lines.append(f"授课方式：{mode}；评分：{detail.get('avgScore', 0)}；评价数：{detail.get('reviewCount', 0)}")

        cohorts = await edu_client.list_series_cohorts(series_id)
        if cohorts:
            lines.append("当前可报班次：")
            for cohort in cohorts[:5]:
                price = cohort.get("salePrice")
                price_text = f"，价格 ¥{price}" if price is not None else ""
                teacher = cohort.get("headTeacherName")
                teacher_text = f"，主讲 {teacher}" if teacher else ""
                start = cohort.get("startDate") or "待定"
                lines.append(
                    f"  - {cohort.get('cohortName', '班次')}（开班 {start}{price_text}{teacher_text}，"
                    f"班次ID {cohort.get('cohortId')}）"
                )
        else:
            lines.append("该课程暂时没有可报的班次。")
        return "\n".join(lines)

    async def _lookup_series_list(self, keyword: str | None) -> str | None:
        series_list = await edu_client.list_series(keyword=keyword)
        if not series_list:
            return None

        lines = ["为你找到以下课程："]
        for index, series in enumerate(series_list[:10], start=1):
            mode = _DELIVERY_MODE_NAMES.get(series.get("deliveryModeCode"), series.get("deliveryModeCode"))
            lines.append(
                f"{index}. 《{series.get('seriesName', '课程')}》（{mode}，"
                f"评分 {series.get('avgScore', 0)}，课程ID {series.get('seriesId')}）"
            )
        return "\n".join(lines)

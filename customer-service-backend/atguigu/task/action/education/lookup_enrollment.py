"""报名与学习进度查询 Action：查询当前用户已报名班次与学习汇总。"""
from typing import Any

from atguigu.domain.state import DialogueState
from atguigu.infrastructure import edu_client
from atguigu.task.action.base import Action, ActionResult

_ENROLL_STATUS_NAMES = {
    "active": "在读",
    "completed": "已完成",
    "cancelled": "已取消",
    "refunded": "已退费",
}


class ActionLookupEnrollment(Action):
    name = "action_lookup_enrollment"

    async def run(self, action_kwargs: dict[str, Any], state: DialogueState) -> ActionResult:
        user_id = state.sender_id

        cohorts = await edu_client.list_my_cohorts(user_id)
        summary = await edu_client.get_learning_summary(user_id)

        text = self._build_summary(cohorts, summary)

        return ActionResult(updated_slots={"enrollment_summary": text})

    def _build_summary(self, cohorts: list[dict] | None, summary: dict | None) -> str:
        lines: list[str] = []

        if summary:
            active = summary.get("activeCohortCount", 0)
            completed = summary.get("completedCohortCount", 0)
            closed = summary.get("cancelledOrRefundedCohortCount", 0)
            lines.append(f"你的学习概况：在读 {active} 个班次，已完成 {completed} 个，取消/退费 {closed} 个。")

        if cohorts:
            lines.append("已报名的班次：")
            for cohort in cohorts[:10]:
                status = _ENROLL_STATUS_NAMES.get(cohort.get("enrollStatusCode"), cohort.get("enrollStatusCode"))
                lines.append(
                    f"  - 《{cohort.get('seriesName', '课程')}》{cohort.get('cohortName', '')}"
                    f"（状态：{status}，报名时间 {cohort.get('enrollAt', '')}，班次ID {cohort.get('cohortId')}）"
                )
        else:
            lines.append("你目前还没有报名任何班次。")

        if summary and summary.get("recentLearningRecords"):
            records = summary["recentLearningRecords"][:5]
            lines.append("最近学习记录：")
            for record in records:
                lines.append(f"  - {record.get('title', '')}（{record.get('occurredAt', '')}）")

        return "\n".join(lines)

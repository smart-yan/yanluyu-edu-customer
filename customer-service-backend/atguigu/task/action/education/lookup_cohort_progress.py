"""班次学习进度查询 Action：查询当前用户在某个班次的学习进度。"""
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


class ActionLookupCohortProgress(Action):
    name = "action_lookup_cohort_progress"

    async def run(self, action_kwargs: dict[str, Any], state: DialogueState) -> ActionResult:
        user_id = state.sender_id
        cohort_id = state.active_task.slots.get("cohort_id")

        if not cohort_id:
            return ActionResult(updated_slots={
                "cohort_progress_summary": "请先告诉我你要查询的班次。",
            })

        progress = await edu_client.get_my_cohort_progress(user_id, cohort_id)
        if progress is None:
            return ActionResult(updated_slots={
                "cohort_progress_summary": "没有查到该班次的学习进度，可能是班次 ID 有误。",
            })

        return ActionResult(updated_slots={
            "cohort_progress_summary": self._build_summary(cohort_id, progress),
        })

    def _build_summary(self, cohort_id: str, progress: dict) -> str:
        status = _ENROLL_STATUS_NAMES.get(progress.get("enrollStatusCode"), progress.get("enrollStatusCode"))
        attendance = progress.get("attendance") or {}
        video = progress.get("video") or {}
        homework = progress.get("homework") or {}
        exam = progress.get("exam") or {}

        return "\n".join([
            f"班次 {cohort_id} 的学习进度（报名状态：{status}）：",
            f"考勤：共 {attendance.get('totalSessions', 0)} 次课，到课 {attendance.get('presentCount', 0)} 次，"
            f"缺勤 {attendance.get('absentCount', 0)} 次。",
            f"视频：共 {video.get('totalVideos', 0)} 个，已完成 {video.get('completedVideos', 0)} 个。",
            f"作业：共 {homework.get('totalHomeworks', 0)} 份，已提交 {homework.get('submittedCount', 0)} 份，"
            f"已批改 {homework.get('correctedCount', 0)} 份。",
            f"考试：共 {exam.get('totalExams', 0)} 场，已提交 {exam.get('submittedCount', 0)} 场。",
        ])

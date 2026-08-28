from dataclasses import dataclass


@dataclass(slots=True)
class KnowledgeIntent:
    id: str
    description: str
    provider_ids: list[str]
    requires_object_type: str | None = None


# 系统支持的所有知识意图（教育场景）
# 课程/班次、订单等动态查询走 task 轨道（flow + action），
# 这里只保留政策类的静态知识意图，由 FAQ/RAG provider 提供。
KNOWLEDGE_INTENTS: dict[str, KnowledgeIntent] = {
    "refund_policy": KnowledgeIntent(
        id="refund_policy", description="退费政策咨询",
        provider_ids=["faq.default", "rag.default"],
    ),
    "enrollment_policy": KnowledgeIntent(
        id="enrollment_policy", description="报名政策咨询",
        provider_ids=["faq.default", "rag.default"],
    ),
    "platform_rule": KnowledgeIntent(
        id="platform_rule", description="平台规则咨询",
        provider_ids=["rag.default"],
    ),
    "general_edu_info": KnowledgeIntent(
        id="general_edu_info", description="教育通用信息咨询",
        provider_ids=["faq.default", "rag.default"],
    ),
}

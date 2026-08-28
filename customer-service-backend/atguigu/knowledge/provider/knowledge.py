"""教育场景知识提供者。

- FaqDefaultProvider：内置静态教育 FAQ（退费/报名政策等）。
- RagDefaultProvider：RAG 检索占位（后续接入向量化知识库）。
"""
from atguigu.domain.state import DialogueState
from atguigu.knowledge.provider.provider import KnowledgeChunk, Provider


_EDU_FAQ_TEXT = """退费政策：
1. 报名后 7 天内且尚未开课，可申请全额退款。
2. 已开课的班次，按已完成课次比例扣除相应费用后退还剩余部分。
3. 退费成功后，报名时使用的优惠券不予退还。

报名政策：
1. 报名前请确认班次的授课方式（线上直播/线上录播/线下面授）与上课时间。
2. 班次报名人数达到上限后将停止报名。
3. 报名需完成支付后方可生效，未支付订单不会占用名额。"""


class RagDefaultProvider(Provider):
    provider_id = "rag.default"

    async def retrival(self, state: DialogueState) -> list[KnowledgeChunk]:
        """调用知识库（TODO) 自行接入【语义检索：向量化】"""
        return [KnowledgeChunk(content="未检索到相关信息")]


class FaqDefaultProvider(Provider):
    provider_id = "faq.default"

    async def retrival(self, state: DialogueState) -> list[KnowledgeChunk]:
        """返回内置的教育常见问题（静态文本，后续可替换为语义检索）。"""
        return [KnowledgeChunk(content=_EDU_FAQ_TEXT)]

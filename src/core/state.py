from typing import Annotated,TypedDict,Optional,Dict,Any
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage

class LawGLMState(TypedDict):
    """
        LawGLM V3.0 企业级状态总线 (全局记忆体)
        大厂规范：使用 TypedDict 严格约束字段，这是 Pydantic 和 LangGraph 的最佳实践。
        这里面的所有数据，都会被自动序列化为 JSONB 存入 PostgreSQL！
        """
    messages:Annotated[list[AnyMessage],add_messages]
    # 2. 意图与路由状态 (大脑决策)
    # 记录大模型判定的下一步该谁执行 (例如："legal_expert", "finance_expert", "END")
    next_node:str

    employee_context:Optional[Dict[str,Any]]

    is_illegal_dismissal:Optional[bool]

    final_compensation_amount:Optional[str]

    error_logs:Optional[str]




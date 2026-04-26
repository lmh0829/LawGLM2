import asyncio
import os
import sys
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, AIMessage, trim_messages, ToolMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

current_file = os.path.abspath(__file__)           # 当前 agent.py
core_dir = os.path.dirname(current_file)           # 第 1 层: core
src_dir = os.path.dirname(core_dir)                # 第 2 层: src
project_root = os.path.dirname(src_dir)            # 第 3 层: LawGLM 根目录

# 强行插入到系统环境变量的最前面
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 这样 Python 就能顺着根目录找到 mcp_servers 了！
from mcp_servers.tools_sever import finance_tools

# 企业级基建
from src.core.config import settings
from src.core.state import LawGLMState
from src.retrieval.hybrid import LawGLMHybridRetriever
from src.core.memory import get_pg_checkpointer

print("🔗 [系统初始化] 正在挂载基建模块...")
retriever = LawGLMHybridRetriever()
llm = ChatOpenAI(api_key=settings.LLM_API_KEY, base_url=settings.LLM_BASE_URL, model=settings.LLM_MODEL_NAME, temperature=0.1)

def trim_memory(messages):
    return trim_messages(messages, max_tokens=10, strategy="last", token_counter=len, include_system=True, allow_partial=False)

def supervisor_node(state: LawGLMState):
    print("🧠 [Supervisor] 正在分析当前意图...")
    messages = trim_memory(state["messages"])
    system_prompt = """你是一个主管。请判断用户接下来的需求：
    1. 涉及法律、规章、合法性：路由给 "legal_expert"
    2. 涉及工号、薪资、算钱：路由给 "finance_expert"
    3. 任务已完成或只是闲聊：路由给 "END"
    你必须且只能返回 JSON: {"next_node": "..."}"""
    current_msgs = [SystemMessage(content=system_prompt)] + messages
    response = llm.bind(response_format={"type": "json_object"}).invoke(current_msgs)
    try:
        decision = json.loads(response.content)
        next_node = decision.get("next_node", "END")
    except:
        next_node = "END"
    return {"next_node": next_node}

def legal_expert_node(state: LawGLMState):
    print("⚖️ [Legal Expert] 正在处理法务相关请求...")
    user_query = state["messages"][-1].content
    docs = retriever.search(user_query)
    retrieved_context = "\n".join([f"[引用条文 {i + 1}]: {doc.page_content}" for i, doc in enumerate(docs)])
    system_prompt = f"""你是公司的顶级法务专员。请根据以下检索到的法条解答用户问题。
        严禁使用你的先验知识，一切以检索到的企业规章为准。
        【知识库上下文】:\n{retrieved_context}
        你必须以 JSON 格式输出，包含：
        1. "reply": 你的专业文字解答（需引用具体条文）。
        2. "is_illegal_dismissal": 布尔值 (true 或 false)。根据法条判断是否违法辞退。"""

    if state.get("error_logs"):
        print("   -> ⚠️ [系统警告] 触发反思机制，正在将错误日志喂给大模型重试...")
        system_prompt += f"\n\n🚨【系统打回重做警告】：报错信息如下：{state['error_logs']}\n务必输出绝对合法的 JSON 格式！"

    messages = trim_memory(state["messages"])
    current_msgs = [SystemMessage(content=system_prompt)] + messages
    response = llm.bind(response_format={"type": "json_object"}).invoke(current_msgs)
    try:
        result = json.loads(response.content)
        reply_text = result.get("reply", "基于当前知识库，无法给出明确的法务建议。")
        is_illegal = result.get("is_illegal_dismissal", False)
        print(f"   -> 🧑‍⚖️ 法务裁决完毕。是否违法: {is_illegal}")
        return {"messages": [AIMessage(content=reply_text)], "is_illegal_dismissal": is_illegal, "error_logs": None}
    except Exception as e:
        error_msg = f"JSON解析失败，异常信息: {str(e)}"
        print(f"   -> ❌ [解析崩溃] {error_msg}")
        return {"error_logs": error_msg}


def finance_expert_node(state: LawGLMState):
    print("🧮 [Finance Expert] 正在接管财务核算，启动本地工具直连模式...")

    is_illegal = state.get("is_illegal_dismissal", False)
    emp_context = state.get("employee_context") or {}

    # 🔥 直接将导入的 finance_tools 绑定给大模型
    llm_with_finance_tools = llm.bind_tools(finance_tools)

    system_prompt = f"""你是公司的顶级财务专员。你需要核算赔偿金。
法务部判定结果：{'【违法辞退(2N)】' if is_illegal else '【合法辞退(N)】'}。
请严格按照步骤：先调用工具获取员工信息，再调用工具算钱。最后给出包含确切金额的文字报告。"""

    messages = trim_memory(state["messages"])
    current_msgs = [SystemMessage(content=system_prompt)] + messages

    # 同步调用大模型
    response = llm_with_finance_tools.invoke(current_msgs)

    loop_count = 0
    while response.tool_calls and loop_count < 5:
        current_msgs.append(response)
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            print(f"   -> 🔧 [本地直连调用] 正在执行: {tool_name}")
            try:
                if tool_name == "get_employee_record" and "record" in emp_context:
                    tool_result = ToolMessage(content=emp_context["record"], tool_call_id=tool_call["id"])
                else:
                    # 在本地工具列表中匹配同名工具并执行
                    tool_to_execute = next((t for t in finance_tools if t.name == tool_name), None)
                    if tool_to_execute:
                        # 原生工具调用
                        result_obj = tool_to_execute.invoke(tool_call["args"])
                        content_str = str(result_obj)
                        tool_result = ToolMessage(content=content_str, tool_call_id=tool_call["id"])
                        if tool_name == "get_employee_record":
                            emp_context["record"] = tool_result.content
                    else:
                        tool_result = ToolMessage(content="未知工具，调用失败。", tool_call_id=tool_call["id"])
            except Exception as e:
                tool_result = ToolMessage(content=f"工具异常: {str(e)}", tool_call_id=tool_call["id"])
            current_msgs.append(tool_result)

        response = llm_with_finance_tools.invoke(current_msgs)
        loop_count += 1

    print("   -> ✅ 财务核算结束。")
    return {"messages": [response], "final_compensation_amount": response.content, "employee_context": emp_context}

def smart_transfer_router(state: LawGLMState):
    next_node = state.get("next_node", "END")
    legal_done = state.get("is_illegal_dismissal") is not None
    last_user_message = ""
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            last_user_message = msg.content
            break

    if next_node == "legal_expert" and legal_done:
        finance_keywords = ["钱", "赔偿", "算", "工资", "薪", "核算", "工号"]
        if any(k in last_user_message for k in finance_keywords):
            return "finance_expert"
        else:
            return "END"
    return next_node

workflow = StateGraph(LawGLMState)
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("legal_expert", legal_expert_node)
workflow.add_node("finance_expert", finance_expert_node)
workflow.add_edge(START, "supervisor")
workflow.add_conditional_edges("supervisor", smart_transfer_router, {"legal_expert": "legal_expert", "finance_expert": "finance_expert", "END": END})
workflow.add_conditional_edges("legal_expert", lambda state: "legal_expert" if state.get("error_logs") else "supervisor", {"legal_expert": "legal_expert", "supervisor": "supervisor"})
workflow.add_edge("finance_expert", "supervisor")

# Pre-compile the app with the synchronous checkpointer manager
with get_pg_checkpointer() as checkpointer:
    lawglm_app = workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=["finance_expert"]
    )
    print("🚀 系统大脑已全栈编译完成，并注入 PostgreSQL 同步记忆引擎！")
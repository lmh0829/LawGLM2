import gradio as gr
from langchain_core.messages import HumanMessage
from src.core.agent import lawglm_app


# 🔥 核心修复：把 async def 换回普通的 def，完全适配同步数据库
def chat_stream(message, history, request: gr.Request):
    """
    流式交互网关：负责连接前端网页与后端 LangGraph 状态机
    """
    thread_id = request.session_hash
    config = {"configurable": {"thread_id": thread_id}}
    output_text = ""

    # 🔥 使用同步的 get_state
    current_state = lawglm_app.get_state(config)

    if current_state.next and "finance_expert" in current_state.next:
        if message.strip().upper() == "YES":
            output_text += "🟢 **[系统授权]** 主管已确认，正在唤醒底层 MCP 财务微服务...\n\n"
            yield output_text

            # 🔥 使用同步的 stream
            for event in lawglm_app.stream(None, config=config):
                pass

            final_state = lawglm_app.get_state(config)
            output_text += f"---\n{final_state.values.get('messages', [])[-1].content}"
            yield output_text
            return
        else:
            output_text += "🔴 **[系统拦截]** 授权已驳回。操作已取消。"
            yield output_text
            return

    output_text += "🔄 **[中枢大脑]** 正在分析业务意图，计算路由走向...\n\n"
    yield output_text

    # 🔥 使用同步的 stream
    for event in lawglm_app.stream({"messages": [HumanMessage(content=message)]}, config=config):
        for node_name, _ in event.items():
            output_text += f"   📍 任务流转：已交由专员节点 **[{node_name}]** 接管处理...\n\n"
            yield output_text

    current_state = lawglm_app.get_state(config)
    if current_state.next and "finance_expert" in current_state.next:
        output_text += "---\n🛑 **【高危操作拦截】**\n系统检测到即将调用底层数据库进行薪酬核算！\n> 请 HR 主管在此回复 `YES` 以授权执行，回复其他内容直接驳回。"
        yield output_text
        return

    final_state = lawglm_app.get_state(config)
    messages = final_state.values.get("messages", [])
    if messages:
        output_text += f"---\n🤖 **LawGLM 结论：**\n{messages[-1].content}"
        yield output_text


with gr.Blocks() as demo:
    gr.Markdown("""
    # 🏢 LawGLM V3.0 企业级智能法务与财务中枢
    **核心架构**：LangGraph 多智能体编排 | **物理外脑**：PostgreSQL 向量检索引擎 (RAG) | **底层手脚**：MCP 微服务架构
    *注意：涉及真实数据库的财务薪酬核算，将强制触发 Human-in-the-loop 人工安全审批。*
    """)

    gr.ChatInterface(
        fn=chat_stream,
        examples=[
            "按照公司规定，员工连续无故旷工3天被辞退，合法吗？",
            "帮我查一下工号 E10023 员工入职多久了？顺便帮我算一下，如果公司违法辞退他，要赔偿多少钱？"
        ],
        fill_height=True
    )

if __name__ == "__main__":
    print("🌐 正在启动 LawGLM Web 网关...")
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        theme=gr.themes.Soft(primary_hue="blue")
    )
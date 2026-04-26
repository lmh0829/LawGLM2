from src.core.config import settings
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import colorama
from colorama import Fore, Style
import os

colorama.init()
def run_environment_probe():
    print(Fore.CYAN + "========================================")
    print(" LawGLM 基座探针发射程序")
    print("========================================" + Style.RESET_ALL)
    print("强行读取测试 OPENAI_API_KEY:", os.getenv("OPENAI_API_KEY"))
    try:
        settings.check_env()
    except Exception as e:
        print(Fore.RED+str(e)+Style.RESET_ALL)
        return
    print(Fore.YELLOW + f"\n正在初始化大模型 [{settings.LLM_MODEL_NAME}]..." + Style.RESET_ALL)
    llm=ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        model=settings.LLM_MODEL_NAME,
        temperature=0.1
    )
    test_query="你好，请用一句话告诉我，你是否已经准备好作为 LawGLM 的核心引擎？"
    print(Fore.BLUE + f"👤 探针发送: {test_query}" + Style.RESET_ALL)
    try:
        response=llm.invoke(
            [HumanMessage(content=test_query)],
            config={"tags":["env_probe","v3_init"]}
        )
        print(Fore.GREEN+ f"🤖 引擎响应: {response.content}" + Style.RESET_ALL)
        print(Fore.MAGENTA + "\n🎉 探针测试完美通过！" + Style.RESET_ALL)
        print(Fore.MAGENTA + "👉 架构师指令：请立刻登录 LangSmith 网页后台，查看是否出现了带 'env_probe' 标签的 Trace！" + Style.RESET_ALL)
    except Exception as e:
        print(Fore.RED + f"\n❌ API 调用失败，请检查网络或秘钥: {e}" + Style.RESET_ALL)
if __name__ == "__main__":
    run_environment_probe()

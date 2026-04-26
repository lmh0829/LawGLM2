import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv

# ================= 增强版 .env 寻址逻辑 =================

BASE_DIR = Path(__file__).resolve().parent.parent.parent
env_path = os.path.join(BASE_DIR, '.env')


if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    load_dotenv(find_dotenv())
class Settings:
    """全局配置中心"""
    LLM_API_KEY = os.getenv("OPENAI_API_KEY")
    LLM_BASE_URL = os.getenv("OPENAI_API_BASE")
    LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "deepseek-chat")

    # 监控配置检查
    LANGSMITH_TRACING = os.getenv("LANGCHAIN_TRACING_V2")
    LANGSMITH_PROJECT = os.getenv("LANGCHAIN_PROJECT")

    @classmethod
    def check_env(cls):
        """启动自检：确保核心秘钥已配置"""
        missing=[]
        if not cls.LLM_API_KEY: missing.append("OPENAI_API_KEY")
        if not os.getenv("LANGCHAIN_API_KEY"): missing.append("LANGCHAIN_API_KEY")

        if missing:
            raise ValueError(f"🚨 致命错误：环境变量缺失 {missing}，请检查 .env 文件！")
        else:
            print(f"✅ 系统环境加载成功 | 监控项目: {cls.LANGSMITH_PROJECT}")
settings = Settings()



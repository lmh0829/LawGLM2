# 🏢 LawGLM V3.0: Enterprise Intelligent Legal & Financial Agent Hub

![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue)
![LangGraph](https://img.shields.io/badge/Architecture-LangGraph-orange)
![Database](https://img.shields.io/badge/Memory-PostgreSQL-336791)
![UI](https://img.shields.io/badge/UI-Gradio-red)

LawGLM V3.0 是一个服务于公司内部的一键开除员工并计算赔偿金的多智能体协同Agent 有了他之后您只需要输入员工的id即可快速办理离职业务

## ✨ 核心特性 (Core Features)

- 🧠 **LangGraph 状态机编排**：基于状态图设计 Supervisor (主管)、Legal Expert (法务)、Finance Expert (财务) 三端路由，支持复杂业务流转。
- 💾 **PostgreSQL 物理外脑**：摒弃脆弱的内存存储，采用全量 PostgreSQL 持久化 Checkpointer，支持多 Thread 会话隔离与历史记忆无限回溯。
- ⚡ **混合架构设计 (Hybrid Execution)**：完美解决 Windows 异步事件循环冲突，采用“主线程同步状态机 + 工具节点原生直连”的架构，兼顾稳定性与性能。
- 🔧 **原生工具链直连 (Native Tooling)**：集成原生 Python 函数作为 LangChain Tools，穿透大模型直达业务数据库进行精确数据抓取与金额核算。
- 🛡️ **Human-in-the-loop 人机协同**：涉及数据库底层的财务高危操作，强制触发前端人工授权 (YES/NO 拦截机制)。

## 🏗️ 系统架构 (Architecture)

1. **Supervisor Node**: 意图识别与流量分发中枢。
2. **Legal Expert Node**: 连接混合检索引擎 (Vector + BM25)，根据企业规章输出 JSON 格式的合法性判决。
3. **Finance Expert Node**: 接收法务判决结果，直接调用本地化财务与 HR 工具函数，输出精确的赔偿金核算报告。

## 📂 目录结构 (Repository Structure)

```text
LawGLM/
├── mcp_servers/           
│   ├── __init__.py
│   └── tools_server.py    # 原生财务与 HR 工具库 (直连 DB)
├── src/
│   ├── core/
│   │   ├── agent.py       # LangGraph 多智能体核心逻辑与路由编排
│   │   ├── config.py      # 全局配置中心 (Pydantic)
│   │   ├── memory.py      # PostgreSQL 同步 Checkpointer
│   │   └── state.py       # 系统全局状态定义 (TypedDict)
│   └── retrieval/
│       └── hybrid.py      # RAG 混合检索引擎
├── web_ui.py              # Gradio 交互式流式前端
├── .env.example           # 环境变量配置模板
├── .gitignore             # Git 忽略文件
└── requirements.txt       # 项目依赖
```

## 🚀 快速开始 (Quick Start)

### 1. 环境准备
确保本机已安装 Python 3.10+ 和 PostgreSQL 15+ 数据库。

```bash
# 克隆仓库
git clone https://github.com/[你的GitHub用户名]/LawGLM.git
cd LawGLM

# 安装依赖
pip install -r requirements.txt
```

### 2. 环境变量配置
复制环境变量模板并填入你的配置：
```bash
cp .env.example .env
```
*(注意：请确保在 `.env` 中填入正确的 `DATABASE_URL` 和 `LLM_API_KEY`)*

### 3. 数据库初始化
在 PostgreSQL 中创建测试数据表并插入数据：
```sql
CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(50),
    hire_date DATE,
    years_of_service NUMERIC,
    monthly_salary NUMERIC,
    contract_type VARCHAR(50)
);

INSERT INTO employees VALUES ('E10023', '李四', '2020-05-01', 4.0, 12000, '固定期限合同');
```

### 4. 启动服务
```bash
python web_ui.py
```
访问控制台输出的本地链接（通常为 `http://127.0.0.1:7860`）即可开启对话。

## 💡 使用示例

尝试在 Web 界面中输入以下 Prompt 触发全链路测试：
> "帮我查一下工号 E10023 员工入职多久了？顺便帮我算一下，如果公司违法辞退他，要赔偿多少钱？"
> ![img.png](img.png)
> ![img_1.png](img_1.png)
> ![img_2.png](img_2.png)
> ![img_3.png](img_3.png)
> ![img_4.png](img_4.png)

## 🤝 贡献指南 (Contributing)
欢迎提交 Pull Request 或 Issue 探讨更优雅的多智能体架构方案。

import psycopg
from langchain_core.tools import tool  # 🔥 换成 LangChain 的原生工具装饰器

# 替换掉原来的 DB_CONFIG
DB_CONFIG = "postgresql://postgres:123456@localhost:5432/postgres"
print("⚙️ LawGLM 财务与HR工具箱已就位 (原生直连模式)")


@tool
def get_employee_record(employee_id: str) -> str:
    """
    【HR数据专员工具】直连 PostgreSQL 业务库，获取员工完整档案。
    """
    print(f"[SQL执行] SELECT * FROM employees WHERE id = {employee_id}")
    try:
        with psycopg.connect(DB_CONFIG) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT name,hire_date,years_of_service,monthly_salary,contract_type FROM employees WHERE employee_id =%s",
                    (employee_id,)
                )
                res = cur.fetchone()
                if res:
                    return (f"【PG库查询成功】\n姓名: {res[0]}\n在职年限: {res[2]}年\n"
                            f"月薪: {res[3]}元\n合同: {res[4]}")
                return f"❌ 工号 {employee_id} 在 PostgreSQL 中不存在。"
    except Exception as e:
        return f"🚨 数据库连接异常: {str(e)}"


@tool
def calculate_severance_pay(monthly_salary: float, years_of_service: float, is_illegal_dismissal: bool = False) -> str:
    """
    【财务专员工具】计算劳动合同解除的经济补偿金 (N) 或违法解除赔偿金 (2N)。
    大模型必须在提取到薪资和年限后，调用此工具获取精准金额，绝对不可自行心算！

    参数说明 :
    - monthly_salary: 离职前12个月的平均月薪 (元)
    - years_of_service: 在本单位工作的总年限 (年)
    - is_illegal_dismissal: 是否为公司违法解除合同 (True/False)
    """
    print(f"[本地工具日志] 收到计算请求: 薪资={monthly_salary}, 年限={years_of_service}, 违法={is_illegal_dismissal}")
    int_years = int(years_of_service)
    remainder = years_of_service - int_years

    if remainder == 0:
        n_months = int_years
    elif remainder <= 0.5:
        n_months = int_years + 0.5
    else:
        n_months = int_years + 1.0

    n_compensation = monthly_salary * n_months

    if is_illegal_dismissal:
        total_pay = n_compensation * 2
        return f"【财务核算结果】按法律规定，工作年限 {years_of_service} 年折算为 {n_months} 个月补偿基数。由于属违法辞退，适用 2N 赔偿标准，最终赔偿金额为：{total_pay:.2f} 元人民币。"
    else:
        return f"【财务核算结果】按法律规定，工作年限 {years_of_service} 年折算为 {n_months} 个月补偿基数。适用 N 补偿标准，最终经济补偿金为：{n_compensation:.2f} 元人民币。"


# 🔥 将工具打包成一个列表，方便 agent.py 直接一键导入
finance_tools = [get_employee_record, calculate_severance_pay]




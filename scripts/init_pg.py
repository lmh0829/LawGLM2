import psycopg
from faker import Faker
import random
from datetime import datetime

CONN_STR = "dbname=postgres user=postgres password=123456 host=localhost port=5432"
fake=Faker('zh_CN')
def init_pg_database():
    print("🐘 正在连接 PostgreSQL 生产环境数据库...")
    try:
        with psycopg.connect(CONN_STR) as conn:
            with conn.cursor() as cur:
                print(" -> [1/3] 初始化 HRIS 核心业务表...")
                cur.execute("DROP TABLE IF EXISTS employees CASCADE;")
                cur.execute("""
                    CREATE TABLE employees (
                        employee_id VARCHAR(255) PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        hire_date DATE NOT NULL,
                        years_of_service DECIMAL(4,1) NOT NULL,
                        monthly_salary DECIMAL(10,2) NOT NULL,
                        contract_type VARCHAR(50),
                        status VARCHAR(20)
                    );
                """)
                print(" -> [2/3] 正在合成 500 条企业级员工档案...")
                contract_types=["无固定期限", "固定期限", "劳务派遣"]
                employees=[]
                today=datetime.now().date()

                for i in range(1,501):
                    emp_id=f"E{10000+i}"
                    hire_date=fake.date_between(start_date="-15y",end_date="-1y")
                    years=round((today-hire_date).days/365.25,1)
                    employees.append((
                        emp_id,
                        fake.name(),
                        hire_date,
                        years,
                        float(round(random.uniform(6000,50000),2)),
                        random.choice(contract_types),
                        "在职"

                    ))
                cur.executemany(
                    "INSERT INTO employees VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    employees
                )
                conn.commit()
                print(f"✅ 物理数据库灌库成功！总计插入 {len(employees)} 条真实记录。")



    except Exception as e:
        print(f"❌ 初始化失败：{e}")

if __name__ == "__main__":
    init_pg_database()
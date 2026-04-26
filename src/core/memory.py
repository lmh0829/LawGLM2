import os
from contextlib import contextmanager
from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:123456@localhost:5432/postgres"
)

print("💾 [海马体系统] 正在初始化 PostgreSQL 同步 Checkpointer 连接池...")

# Create the synchronous pool
pool = ConnectionPool(
    conninfo=DB_URL,
    max_size=20,
    kwargs={
        "autocommit": True,
        "prepare_threshold": 0
    }
)

@contextmanager
def get_pg_checkpointer():
    """
    Synchronous context manager for the checkpointer.
    """
    checkpointer = PostgresSaver(pool)
    checkpointer.setup() # Ensure tables exist
    try:
        yield checkpointer
    finally:
        pass

def close_pool():
    pool.close()
    print("🔌 [海马体系统] 数据库连接池已安全关闭。")
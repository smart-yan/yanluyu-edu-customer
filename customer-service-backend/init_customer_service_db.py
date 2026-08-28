"""初始化客服系统的 customer_service 数据库与对话状态表。"""
import pymysql
from sqlalchemy.engine import make_url

from atguigu.config.settings import settings


def main() -> None:
    url = make_url(settings.database_url)
    host = url.host or "127.0.0.1"
    port = url.port or 3306
    user = url.username or "root"
    password = url.password or ""
    database = url.database or "customer_service"

    # 1. 建库（不带 database 连接）
    conn = pymysql.connect(host=host, port=port, user=user, password=password, charset="utf8mb4")
    try:
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4")
        conn.commit()
    finally:
        conn.close()

    # 2. 建表（与 DialogueRecord 结构一致）
    ddl = f"""
        CREATE TABLE IF NOT EXISTS `{database}`.`dialogue_states` (
            sender_id VARCHAR(255) NOT NULL,
            state_json TEXT NOT NULL,
            PRIMARY KEY (sender_id)
        ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4
    """
    conn = pymysql.connect(
        host=host, port=port, user=user, password=password, database=database, charset="utf8mb4"
    )
    try:
        with conn.cursor() as cur:
            cur.execute(ddl)
        conn.commit()
    finally:
        conn.close()

    print(f"数据库 {database} 与表 dialogue_states 初始化完成")


if __name__ == "__main__":
    main()

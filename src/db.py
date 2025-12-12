import psycopg2
from psycopg2 import pool

from src.settings import DB_CONFIG, logger


connection_pool: pool.SimpleConnectionPool | None = None


def init_db_pool(min_conn: int = 1, max_conn: int = 10):
    global connection_pool
    
    try:
        connection_pool = pool.SimpleConnectionPool(
            min_conn,
            max_conn,
            **DB_CONFIG
        )
        logger.info('Пул соединений создан')
        return True
    except Exception as e:
        logger.error('Ошибка создания пула соединений:', e)
        return False


def close_pool():
    global connection_pool
    
    if connection_pool:
        connection_pool.closeall()
        logger.info('Пул соединений закрыт')


def execute_scalar(sql: str) -> int | float:
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql)
            result = cursor.fetchone()
            if result is None:
                return 0
            return result[0]
    finally:
        conn.close()
    
        
def test_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.close()
        return True
    except Exception as e:
        logger.error('Ошибка проверки соединения', e)
        return False

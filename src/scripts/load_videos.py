import json
import pathlib
import sys

import psycopg2
from psycopg2.extras import execute_batch

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from src.settings import DB_CONFIG, VIDEOS_JSON_PATH, logger


def read_json_file(file_path: pathlib.Path) -> dict:
    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    return data


def insert_data_to_db(conn, data: dict):
    # Подготовка данных для вставки
    videos_data = []
    snapshots_data = []
    
    for video in data.get('videos', []):
        videos_data.append((
            video['id'],
            video['video_created_at'],
            video['views_count'],
            video['likes_count'],
            video['reports_count'],
            video['comments_count'],
            video['creator_id'],
            video['created_at'],
            video['updated_at']
        ))
    
        for snapshot in video.get('snapshots', []):
            snapshots_data.append((
                    snapshot['id'],
                    snapshot['video_id'],
                    snapshot['views_count'],
                    snapshot['likes_count'],
                    snapshot['reports_count'],
                    snapshot['comments_count'],
                    snapshot['delta_views_count'],
                    snapshot['delta_likes_count'],
                    snapshot['delta_reports_count'],
                    snapshot['delta_comments_count'],
                    snapshot['created_at'],
                    snapshot['updated_at']
                ))
    
    # Проверка наличия данных перед выполнением вставки
    if not videos_data or not snapshots_data:
        msg = "No data to insert"
        raise ValueError(msg)
    
    # Создание подключения к БД    
    cursor = conn.cursor()
    
    # Загрузка данных в таблицу videos
    execute_batch(cursor, """
    INSERT INTO videos (id, video_created_at, views_count, likes_count,
                       reports_count, comments_count, creator_id,
                       created_at, updated_at)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (id) DO NOTHING
    """, videos_data)
    
    # Загрузка данных в таблицу video_snapshots
    execute_batch(cursor, """
    INSERT INTO video_snapshots (id, video_id, views_count, likes_count,
                                reports_count, comments_count, delta_views_count,
                                delta_likes_count, delta_reports_count,
                                delta_comments_count, created_at, updated_at)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (id) DO NOTHING
    """, snapshots_data)
    
    # Фиксация изменений и закрытие подключения
    conn.commit()
    cursor.close()
    conn.close()


def main():
    # Создание подключения к БД
    conn = psycopg2.connect(**DB_CONFIG)
    
    # Чтение JSON файла (не существует -> завершить работу)    
    if not VIDEOS_JSON_PATH.exists():
        msg = f"File {VIDEOS_JSON_PATH} does not exist"
        raise FileNotFoundError(msg)
    
    videos_data = read_json_file(VIDEOS_JSON_PATH)

    # Вставка данных в таблицу videos
    insert_data_to_db(conn, videos_data)


if __name__ == '__main__':
    main()
    logger.info(f"Data from file \033[3m{VIDEOS_JSON_PATH.name}\033[0m has been successfully loaded into DB \033[3m{DB_CONFIG['database']}\033[0m")

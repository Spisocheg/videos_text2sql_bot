import os
import pathlib
import logging

from dotenv import load_dotenv


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()


PROJECT_DIR = pathlib.Path(__file__).parent.parent

load_dotenv(PROJECT_DIR / '.env')


# DB settings
POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')
POSTGRES_DB = os.getenv('POSTGRES_DB', 'videos')
POSTGRES_USER = os.getenv('POSTGRES_USER')
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD')

DB_CONFIG = {
    'host': POSTGRES_HOST,
    'port': POSTGRES_PORT,
    'database': POSTGRES_DB,
    'user': POSTGRES_USER,
    'password': POSTGRES_PASSWORD,
}


# TG bot settings
BOT_TOKEN = os.getenv('BOT_TOKEN', None)
if not BOT_TOKEN:
    raise Exception("BOT_TOKEN isn't set in .env file")


# GigaChat settings
GIGACHAT_AUTH_KEY = os.getenv('GIGACHAT_AUTH_KEY')
GIGACHAT_SCOPE = os.getenv('GIGACHAT_SCOPE')
if not GIGACHAT_AUTH_KEY or not GIGACHAT_SCOPE:
    raise Exception("GIGACHAT_AUTH_KEY or GIGACHAT_SCOPE isn't set in .env file")


# Other required file paths
VIDEOS_JSON_PATH = PROJECT_DIR / 'videos.json'

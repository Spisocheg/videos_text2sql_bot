import sys
import pathlib
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from src.settings import BOT_TOKEN, logger
from src.bot.ai_api.gigachat_text2sql import text_to_sql
from src.db import execute_scalar, test_connection, init_db_pool, close_pool


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer('Привет! Я - Telegram-бот для аналитики по видео на основе задач на естественном языке.' \
                         '\n\nЗадай мне вопрос о данных в таблицах, а я верну тебе число - результат выполнении SQL-запроса из твоего сообщения.')


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer('Примеры сообщений, которые я могу обработать:\n\n' \
                         '- Сколько всего видео есть в системе?\n' \
                         '- Сколько видео у креатора с id 7 вышло с 1 ноября 2025 по 5 ноября 2025 включительно?\n' \
                         '- Сколько видео набрало больше 100 000 просмотров за всё время?\n' \
                         '- На сколько просмотров в сумме выросли все видео 28 ноября 2025?\n' \
                         '- Сколько разных видео получали новые просмотры 27 ноября 2025?')


@dp.message()
async def handle_message(message: Message):
    user_query = message.text
    
    try:
        # processing_msg = await message.answer('Обрабатываю запрос...')
        logger.info(f'Пользователь: {message.from_user.id}; запрос: {user_query}')
        
        # 1. Генерация SQL через GigaChat
        sql = text_to_sql(user_query)
        logger.info(f'Пользователь: {message.from_user.id}; сгенерирован SQL: {sql}')
        
        # 2. Проверка на опасные SQL-injection
        dangerous_keywords = [' drop ', ' delete ', ' update ', ' insert ', ' alter ', ' truncate ', ' create ']
        sql_lower = sql.lower()
        
        if any(keyword in sql_lower for keyword in dangerous_keywords):
            # await processing_msg.delete()
            await message.answer(
                'Обнаружена попытка модификации данных!\n\n'
                'Бот может выполнять только SELECT запросы.'
            )
            logger.warning(f'Пользователь: {message.from_user.id}; заблокирован опасный SQL: {sql}')
            return
        
        # 3. Выполнение SQL-запроса
        result = execute_scalar(sql)
        logger.info(f'Пользователь: {message.from_user.id}; результат: {result}')
        
        # 4. Отправка результат пользователю
        # await processing_msg.delete()
        await message.answer(str(result))
    
    except Exception as e:
        logger.error(f"Ошибка: {e}", exc_info=True)
        
        # try:
        #     await processing_msg.delete()
        # except:
        #     pass
        
        # Обработка для ошибок БД
        error_text = str(e)
        if "Потеряно соединение" in error_text or "Connection" in error_text:
            error_message = "К сожалению, по техническим причинам сервис временно недоступен :("
        else:
            error_message = f"Произошла ошибка:\n\n`{error_text}`\n\nПопробуйте переформулировать вопрос."
        
        await message.answer(error_message, parse_mode="Markdown")


async def startup():
    logger.info('Запуск бота')
    
    if not test_connection():
        msg = 'Ошибка подключения к базе данных'
        raise Exception(msg)
    logger.info('Соединение к БД успешно')
    
    if not init_db_pool(min_conn=2, max_conn=10):
        msg = 'Пул не создан, завершение работы'
        raise Exception(msg)

    logger.info('Подготовка к работе прошла успешна. Бот доступен')


async def shutdown():
    close_pool()
    await bot.session.close()
    

async def main():
    try:
        await startup()
        await dp.start_polling(bot, skip_updates=True)
    except KeyboardInterrupt:
        logger.info("Остановка")
    except:
        pass
    finally:
        await shutdown()


if __name__ == '__main__':
    asyncio.run(main())

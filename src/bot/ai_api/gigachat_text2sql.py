from datetime import datetime
import pathlib
from string import Template

from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

from src.settings import GIGACHAT_AUTH_KEY, GIGACHAT_SCOPE


# Путь к промпту
PROMPT_FILE_PATH = pathlib.Path(__file__).parent / 'text2sql_prompt.txt'


def get_system_prompt() -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    
    with open(PROMPT_FILE_PATH, 'r', encoding='utf-8') as f:
        prompt_template = Template(f.read())
        
    return prompt_template.substitute(today=today)


def text_to_sql(user_query: str) -> str:
    """Преобразует текстовый вопрос в SQL через GigaChat"""
    with GigaChat(
        credentials=GIGACHAT_AUTH_KEY,
        scope=GIGACHAT_SCOPE,
        verify_ssl_certs=False
    ) as giga:
        payload = Chat(
            messages=[
                Messages(
                    role=MessagesRole.SYSTEM,
                    content=get_system_prompt()
                ),
                Messages(
                    role=MessagesRole.USER,
                    content=user_query
                )
            ],
            temperature=0.1,
            max_tokens=400
        )
        
        response = giga.chat(payload)
        
        sql = response.choices[0].message.content.strip()
        
        # Убрать markdown если есть
        sql = sql.replace('```', '').strip()
        
        return sql

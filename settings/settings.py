import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Конфигурация приложения из переменных окружения"""
    
    DB_URL = os.getenv('DB_URL', 'sqlite:///./securefm.db')
    SANDBOX_PATH = os.getenv('SANDBOX_PATH', './sandbox_data')
    
    @classmethod
    def get_db_url(cls) -> str:
        """Возвращает URL для подключения к БД"""
        return cls.DB_URL
    
    @classmethod
    def get_sandbox_path(cls) -> Path:
        """Возвращает абсолютный путь к sandbox директории"""
        path = Path(cls.SANDBOX_PATH).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path

import time
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError

from settings.settings import Config
from database.models import Base

logger = logging.getLogger(__name__)

engine = None
SessionLocal = None


def init_db():
    """Инициализирует подключение к базе данных"""
    global engine, SessionLocal
    
    db_url = Config.get_db_url()
    logger.info(f"Connecting to database: {db_url}")
    
    try:
        engine = create_engine(db_url, echo=False)
        
        # Проверка подключения
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        
        SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        logger.info("Successfully connected to database")
        
        # Создание таблиц
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


def get_db() -> Session:
    """
    Создает новую сессию базы данных
    
    Returns:
        Объект сессии SQLAlchemy
    """
    if SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return SessionLocal()

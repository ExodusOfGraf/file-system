from typing import Optional
from sqlalchemy.orm import Session
from database.models import User, File, Operation


def create_user(db: Session, username: str, password_hash: str) -> User:
    """
    Создает нового пользователя (защита от SQL injection через ORM)
    
    Args:
        db: Сессия базы данных
        username: Имя пользователя
        password_hash: Хешированный пароль
        
    Returns:
        Созданный объект User
    """
    user = User(username=username, password_hash=password_hash)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """
    Получает пользователя по имени (защита от SQL injection через ORM)
    
    Args:
        db: Сессия базы данных
        username: Имя пользователя
        
    Returns:
        Объект User или None если не найден
    """
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """
    Получает пользователя по ID
    
    Args:
        db: Сессия базы данных
        user_id: ID пользователя
        
    Returns:
        Объект User или None если не найден
    """
    return db.query(User).filter(User.id == user_id).first()


def create_file_metadata(db: Session, filename: str, size: int, location: str, owner_id: int) -> File:
    """
    Создает запись метаданных файла
    
    Args:
        db: Сессия базы данных
        filename: Имя файла
        size: Размер файла в байтах
        location: Путь к файлу
        owner_id: ID владельца файла
        
    Returns:
        Созданный объект File
    """
    file = File(filename=filename, size=size, location=location, owner_id=owner_id)
    db.add(file)
    db.commit()
    db.refresh(file)
    return file


def log_operation(db: Session, operation_type: str, user_id: int, file_id: Optional[int] = None):
    """
    Логирует операцию пользователя
    
    Args:
        db: Сессия базы данных
        operation_type: Тип операции (create, read, delete и т.д.)
        user_id: ID пользователя
        file_id: ID файла (опционально)
    """
    operation = Operation(operation_type=operation_type, user_id=user_id, file_id=file_id)
    db.add(operation)
    db.commit()

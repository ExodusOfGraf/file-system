import re
from pathlib import Path
from settings.settings import Config


class PathTraversalError(Exception):
    """Исключение при попытке обхода путей"""
    pass


class InvalidFilenameError(Exception):
    """Исключение при недопустимом имени файла"""
    pass


def validate_filename(filename: str) -> bool:
    """
    Проверяет имя файла на допустимые символы
    
    Args:
        filename: Имя файла для проверки
        
    Returns:
        True если имя допустимо
        
    Raises:
        InvalidFilenameError: Если имя содержит недопустимые символы
    """
    # Белый список: буквы, цифры, точка, дефис, подчеркивание, слеш для путей
    if not re.match(r'^[a-zA-Z0-9._/\-]+$', filename):
        raise InvalidFilenameError(
            f"Недопустимые символы в имени файла. "
            f"Разрешены только: буквы, цифры, точка, дефис, подчеркивание, слеш"
        )
    
    # Проверка на максимальную длину
    if len(filename) > 255:
        raise InvalidFilenameError("Имя файла слишком длинное (макс. 255 символов)")
    
    # Проверка на опасные последовательности
    dangerous = ['..', '//', '\\', '\x00']
    for pattern in dangerous:
        if pattern in filename:
            raise InvalidFilenameError(f"Обнаружена опасная последовательность: {pattern}")
    
    return True


def resolve_path(user_path: str) -> Path:
    """
    Проверяет и нормализует путь, предотвращая path traversal атаки
    
    Args:
        user_path: Путь, предоставленный пользователем
        
    Returns:
        Безопасный абсолютный путь внутри sandbox
        
    Raises:
        PathTraversalError: Если путь выходит за пределы sandbox
        InvalidFilenameError: Если имя файла содержит недопустимые символы
    """
    # Валидация имени файла
    validate_filename(user_path)
    
    base_dir = Config.get_sandbox_path()
    
    # Объединяем базовую директорию с пользовательским путем
    full_path = (base_dir / user_path).resolve()
    
    # Проверяем, что результирующий путь находится внутри базовой директории
    try:
        full_path.relative_to(base_dir)
    except ValueError:
        raise PathTraversalError(
            f"Доступ запрещен: попытка выхода за пределы рабочей директории"
        )
    
    return full_path

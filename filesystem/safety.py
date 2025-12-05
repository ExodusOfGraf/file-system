from pathlib import Path
from settings.settings import Config


class PathTraversalError(Exception):
    """Исключение при попытке обхода путей"""
    pass


def resolve_path(user_path: str) -> Path:
    """
    Проверяет и нормализует путь, предотвращая path traversal атаки
    
    Args:
        user_path: Путь, предоставленный пользователем
        
    Returns:
        Безопасный абсолютный путь внутри sandbox
        
    Raises:
        PathTraversalError: Если путь выходит за пределы sandbox
    """
    base_dir = Config.get_sandbox_path()
    
    # Объединяем базовую директорию с пользовательским путем
    full_path = (base_dir / user_path).resolve()
    
    # Проверяем, что результирующий путь находится внутри базовой директории
    try:
        full_path.relative_to(base_dir)
    except ValueError:
        raise PathTraversalError(f"Access denied: path traversal attempt - {user_path}")
    
    return full_path

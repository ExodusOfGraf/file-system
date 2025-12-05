import os
import shutil
import threading
from pathlib import Path
from typing import List
from filesystem.safety import resolve_path

# Mutex для защиты от race conditions
file_lock = threading.RLock()


def list_drives() -> List[str]:
    """
    Возвращает список доступных дисков/точек монтирования
    
    Returns:
        Список путей к дискам
    """
    # В Linux/Docker обычно работаем с корневой ФС
    return ["/"]


def list_directory(path: str) -> List[dict]:
    """
    Возвращает список файлов и директорий
    
    Args:
        path: Путь к директории (относительно sandbox)
        
    Returns:
        Список словарей с информацией о файлах
    """
    safe_path = resolve_path(path)
    
    if not safe_path.exists():
        raise FileNotFoundError(f"Directory not found: {path}")
    
    if not safe_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {path}")
    
    result = []
    for item in safe_path.iterdir():
        result.append({
            'name': item.name,
            'size': item.stat().st_size if item.is_file() else 0,
            'is_dir': item.is_dir(),
            'mode': oct(item.stat().st_mode)
        })
    
    return result


def read_file(path: str) -> str:
    """
    Читает содержимое текстового файла (с защитой от race conditions)
    
    Args:
        path: Путь к файлу
        
    Returns:
        Содержимое файла в виде строки
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        with open(safe_path, 'r', encoding='utf-8') as f:
            return f.read()


def write_file(path: str, content: str):
    """
    Записывает содержимое в текстовый файл (с защитой от race conditions)
    
    Args:
        path: Путь к файлу
        content: Содержимое для записи
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        safe_path.parent.mkdir(parents=True, exist_ok=True)
        with open(safe_path, 'w', encoding='utf-8') as f:
            f.write(content)


def delete_file(path: str):
    """
    Удаляет файл (с защитой от race conditions)
    
    Args:
        path: Путь к файлу
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        if safe_path.is_file():
            safe_path.unlink()
        elif safe_path.is_dir():
            shutil.rmtree(safe_path)
        else:
            raise FileNotFoundError(f"File not found: {path}")


def copy_file(src: str, dst: str):
    """
    Копирует файл (с защитой от race conditions)
    
    Args:
        src: Исходный путь
        dst: Путь назначения
    """
    safe_src = resolve_path(src)
    safe_dst = resolve_path(dst)
    
    with file_lock:
        if safe_src.is_file():
            safe_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(safe_src, safe_dst)
        elif safe_src.is_dir():
            shutil.copytree(safe_src, safe_dst)
        else:
            raise FileNotFoundError(f"Source not found: {src}")


def move_file(src: str, dst: str):
    """
    Перемещает файл (с защитой от race conditions)
    
    Args:
        src: Исходный путь
        dst: Путь назначения
    """
    safe_src = resolve_path(src)
    safe_dst = resolve_path(dst)
    
    with file_lock:
        safe_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(safe_src), str(safe_dst))


def create_directory(path: str):
    """
    Создает директорию
    
    Args:
        path: Путь к создаваемой директории
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        safe_path.mkdir(parents=True, exist_ok=True)


def delete_directory(path: str):
    """
    Удаляет директорию
    
    Args:
        path: Путь к директории
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        if safe_path.is_dir():
            shutil.rmtree(safe_path)
        else:
            raise NotADirectoryError(f"Not a directory: {path}")

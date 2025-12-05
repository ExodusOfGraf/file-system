import json
import xml.etree.ElementTree as ET
from typing import Any, Dict
from filesystem.safety import resolve_path
from filesystem.operations import file_lock


def read_json(path: str) -> Any:
    """
    Читает и парсит JSON файл (безопасная десериализация)
    
    Args:
        path: Путь к JSON файлу
        
    Returns:
        Распарсенные данные
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        with open(safe_path, 'r', encoding='utf-8') as f:
            # json.load безопасен - не выполняет код
            return json.load(f)


def write_json(path: str, data: Any):
    """
    Записывает данные в JSON файл
    
    Args:
        path: Путь к файлу
        data: Данные для записи (должны быть JSON-сериализуемыми)
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        safe_path.parent.mkdir(parents=True, exist_ok=True)
        with open(safe_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


def read_xml(path: str) -> Dict[str, str]:
    """
    Читает и парсит XML файл (безопасная десериализация)
    
    Args:
        path: Путь к XML файлу
        
    Returns:
        Словарь с данными из XML
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        tree = ET.parse(safe_path)
        root = tree.getroot()
        
        # Простая структура для демонстрации
        result = {
            'tag': root.tag,
            'text': root.text or '',
            'attrib': root.attrib
        }
        
        # Добавляем дочерние элементы
        for child in root:
            result[child.tag] = child.text or ''
        
        return result


def write_xml(path: str, data: Dict[str, str]):
    """
    Записывает данные в XML файл
    
    Args:
        path: Путь к файлу
        data: Словарь с данными для записи
    """
    safe_path = resolve_path(path)
    
    with file_lock:
        safe_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Создаем корневой элемент
        root = ET.Element('root')
        
        # Добавляем данные
        for key, value in data.items():
            child = ET.SubElement(root, key)
            child.text = str(value)
        
        # Форматируем и записываем
        tree = ET.ElementTree(root)
        ET.indent(tree, space='  ')
        tree.write(safe_path, encoding='utf-8', xml_declaration=True)

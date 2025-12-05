import zipfile
from pathlib import Path
from filesystem.safety import resolve_path

# Константы для защиты от ZIP-бомб
MAX_DECOMPRESSED_SIZE = 100 * 1024 * 1024  # 100 MB
MAX_COMPRESSION_RATIO = 100  # 100:1


class ZipBombError(Exception):
    """Исключение при обнаружении ZIP-бомбы"""
    pass


def create_zip(source: str, target: str):
    """
    Создает ZIP архив из файла или директории
    
    Args:
        source: Путь к исходному файлу/директории
        target: Путь к создаваемому архиву
    """
    safe_source = resolve_path(source)
    safe_target = resolve_path(target)
    
    with zipfile.ZipFile(safe_target, 'w', zipfile.ZIP_DEFLATED) as zipf:
        if safe_source.is_file():
            zipf.write(safe_source, safe_source.name)
        elif safe_source.is_dir():
            for file_path in safe_source.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(safe_source.parent)
                    zipf.write(file_path, arcname)
        else:
            raise FileNotFoundError(f"Source not found: {source}")


def extract_zip(source: str, target: str):
    """
    Извлекает ZIP архив с защитой от ZIP-бомб и Zip Slip
    
    Args:
        source: Путь к ZIP архиву
        target: Директория для извлечения
        
    Raises:
        ZipBombError: При обнаружении ZIP-бомбы
    """
    safe_source = resolve_path(source)
    safe_target = resolve_path(target)
    
    safe_target.mkdir(parents=True, exist_ok=True)
    
    with zipfile.ZipFile(safe_source, 'r') as zipf:
        total_size = 0
        
        for info in zipf.infolist():
            # Защита от ZIP-бомб: проверка compression ratio
            if info.compress_size > 0:
                ratio = info.file_size / info.compress_size
                if ratio > MAX_COMPRESSION_RATIO:
                    raise ZipBombError(
                        f"ZIP bomb detected: compression ratio {ratio:.1f}:1 "
                        f"exceeds limit {MAX_COMPRESSION_RATIO}:1 for {info.filename}"
                    )
            
            # Защита от ZIP-бомб: проверка общего размера
            total_size += info.file_size
            if total_size > MAX_DECOMPRESSED_SIZE:
                raise ZipBombError(
                    f"ZIP bomb detected: total decompressed size {total_size} bytes "
                    f"exceeds limit {MAX_DECOMPRESSED_SIZE} bytes"
                )
            
            # Защита от Zip Slip: проверка пути
            extract_path = (safe_target / info.filename).resolve()
            try:
                extract_path.relative_to(safe_target)
            except ValueError:
                raise ZipBombError(f"Illegal file path in archive: {info.filename}")
            
            # Извлекаем файл
            zipf.extract(info, safe_target)

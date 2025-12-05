"""
Тесты для проверки защиты от Path Traversal
"""
import pytest
import tempfile
from pathlib import Path
from filesystem.safety import resolve_path, PathTraversalError
from settings.settings import Config


def test_path_traversal_protection():
    """Тест защиты от path traversal атак"""
    
    # Попытка выйти за пределы sandbox
    with pytest.raises(PathTraversalError):
        resolve_path("../../../etc/passwd")
    
    with pytest.raises(PathTraversalError):
        resolve_path("../../..")
    
    with pytest.raises(PathTraversalError):
        resolve_path("/etc/passwd")


def test_valid_paths():
    """Тест корректных путей"""
    
    # Эти пути должны быть разрешены
    valid_paths = [
        "test.txt",
        "subdir/file.txt",
        "./file.txt",
        "data/nested/deep/file.json"
    ]
    
    for path in valid_paths:
        try:
            resolved = resolve_path(path)
            assert resolved is not None
            # Проверяем, что путь внутри sandbox
            base = Config.get_sandbox_path()
            assert str(resolved).startswith(str(base))
        except PathTraversalError:
            pytest.fail(f"Valid path {path} was rejected")


def test_normalized_paths():
    """Тест нормализации путей"""
    
    # Пути с . и .. внутри sandbox должны нормализоваться
    path1 = resolve_path("./test.txt")
    path2 = resolve_path("test.txt")
    
    assert path1 == path2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

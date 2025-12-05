#!/usr/bin/env python3
"""
Скрипт для создания ZIP-бомбы для тестирования защиты
ВНИМАНИЕ: Используйте только для тестирования!
"""

import zipfile
import os


def create_zipbomb(output_file="zipbomb.zip", size_mb=10, compression_level=9):
    """
    Создает ZIP-бомбу для тестирования
    
    Args:
        output_file: Имя выходного файла
        size_mb: Размер несжатых данных в МБ
        compression_level: Уровень сжатия (0-9)
    """
    print(f"🔧 Создание ZIP-бомбы: {output_file}")
    print(f"📊 Размер несжатых данных: {size_mb} MB")
    
    # Создаем большой файл из нулей (хорошо сжимается)
    data_size = size_mb * 1024 * 1024
    chunk_size = 1024 * 1024  # 1 MB за раз
    
    # Создаем временный файл
    temp_file = "temp_large_file.txt"
    print(f"📝 Создание временного файла...")
    
    with open(temp_file, 'wb') as f:
        remaining = data_size
        while remaining > 0:
            write_size = min(chunk_size, remaining)
            f.write(b'0' * write_size)
            remaining -= write_size
            progress = ((data_size - remaining) / data_size) * 100
            print(f"\r   Прогресс: {progress:.1f}%", end='')
    
    print(f"\n✅ Временный файл создан: {os.path.getsize(temp_file) / (1024*1024):.2f} MB")
    
    # Создаем ZIP архив
    print(f"📦 Создание ZIP архива...")
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED, compresslevel=compression_level) as zipf:
        zipf.write(temp_file, "large_file.txt")
    
    # Удаляем временный файл
    os.remove(temp_file)
    
    # Статистика
    zip_size = os.path.getsize(output_file)
    ratio = data_size / zip_size if zip_size > 0 else 0
    
    print(f"\n✅ ZIP-бомба создана!")
    print(f"📊 Статистика:")
    print(f"   Размер ZIP: {zip_size / 1024:.2f} KB")
    print(f"   Размер после распаковки: {data_size / (1024*1024):.2f} MB")
    print(f"   Коэффициент сжатия: {ratio:.1f}:1")
    
    if ratio > 100:
        print(f"\n⚠️  ВНИМАНИЕ: Коэффициент сжатия {ratio:.1f}:1 превышает лимит 100:1")
        print(f"   Ваша защита должна заблокировать этот файл!")
    else:
        print(f"\n✅ Коэффициент сжатия {ratio:.1f}:1 в пределах нормы")


def create_nested_zipbomb(output_file="nested_zipbomb.zip", levels=3):
    """
    Создает вложенную ZIP-бомбу (ZIP в ZIP в ZIP...)
    
    Args:
        output_file: Имя выходного файла
        levels: Количество уровней вложенности
    """
    print(f"🔧 Создание вложенной ZIP-бомбы: {output_file}")
    print(f"📊 Уровней вложенности: {levels}")
    
    # Создаем базовый файл
    base_file = "base.txt"
    with open(base_file, 'w') as f:
        f.write('0' * (10 * 1024 * 1024))  # 10 MB
    
    current_file = base_file
    
    for level in range(levels):
        zip_name = f"level_{level}.zip"
        print(f"📦 Создание уровня {level + 1}/{levels}...")
        
        with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(current_file)
        
        if current_file != base_file:
            os.remove(current_file)
        
        current_file = zip_name
    
    # Переименовываем финальный файл
    os.rename(current_file, output_file)
    os.remove(base_file)
    
    print(f"✅ Вложенная ZIP-бомба создана: {output_file}")


def create_many_files_zipbomb(output_file="many_files_zipbomb.zip", num_files=1000):
    """
    Создает ZIP с большим количеством файлов
    
    Args:
        output_file: Имя выходного файла
        num_files: Количество файлов
    """
    print(f"🔧 Создание ZIP с множеством файлов: {output_file}")
    print(f"📊 Количество файлов: {num_files}")
    
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for i in range(num_files):
            filename = f"file_{i:04d}.txt"
            data = f"File number {i}\n" * 1000
            zipf.writestr(filename, data)
            
            if (i + 1) % 100 == 0:
                print(f"\r   Создано файлов: {i + 1}/{num_files}", end='')
    
    print(f"\n✅ ZIP с {num_files} файлами создан: {output_file}")


if __name__ == "__main__":
    print("╔" + "═"*60 + "╗")
    print("║" + " "*15 + "🧪 ГЕНЕРАТОР ZIP-БОМБ" + " "*23 + "║")
    print("║" + " "*15 + "Для тестирования защиты" + " "*21 + "║")
    print("╚" + "═"*60 + "╝\n")
    
    print("Выберите тип ZIP-бомбы:")
    print("1. Обычная ZIP-бомба (высокий коэффициент сжатия)")
    print("2. Вложенная ZIP-бомба (ZIP в ZIP)")
    print("3. ZIP с множеством файлов")
    print("4. Создать все типы")
    print("0. Выход")
    
    choice = input("\nВаш выбор: ").strip()
    
    if choice == "1":
        size = input("Размер несжатых данных в MB (по умолчанию 10): ").strip()
        size = int(size) if size else 10
        create_zipbomb("zipbomb.zip", size_mb=size)
    
    elif choice == "2":
        levels = input("Количество уровней вложенности (по умолчанию 3): ").strip()
        levels = int(levels) if levels else 3
        create_nested_zipbomb("nested_zipbomb.zip", levels=levels)
    
    elif choice == "3":
        num = input("Количество файлов (по умолчанию 1000): ").strip()
        num = int(num) if num else 1000
        create_many_files_zipbomb("many_files_zipbomb.zip", num_files=num)
    
    elif choice == "4":
        print("\n" + "="*60)
        create_zipbomb("zipbomb.zip", size_mb=10)
        print("\n" + "="*60)
        create_nested_zipbomb("nested_zipbomb.zip", levels=3)
        print("\n" + "="*60)
        create_many_files_zipbomb("many_files_zipbomb.zip", num_files=1000)
        print("\n" + "="*60)
        print("\n✅ Все ZIP-бомбы созданы!")
    
    elif choice == "0":
        print("Выход...")
    
    else:
        print("❌ Неверный выбор")
    
    print("\n📝 Как протестировать:")
    print("   1. Запустите: python main.py")
    print("   2. Войдите в систему")
    print("   3. Выберите опцию [13] Распаковать ZIP архив")
    print("   4. Укажите путь к созданной ZIP-бомбе")
    print("   5. Защита должна заблокировать распаковку!")

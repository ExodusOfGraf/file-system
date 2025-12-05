#!/usr/bin/env python3
"""
Secure File Manager - Безопасный файловый менеджер
Консольное приложение для управления файлами с защитой от основных уязвимостей
"""

import sys
import logging
from typing import Optional

from settings.settings import Config
from database.database import init_db, get_db
from database.operations import create_user, get_user_by_username, log_operation, create_file_metadata
from database.models import User
from core_auth.password import hash_password, check_password
from helpers.input import read_line, read_password
from helpers.i18n import t, set_language
import filesystem.operations as fs_ops
import filesystem.structured as fs_struct
import filesystem.archive as fs_arch

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Глобальная переменная для текущего пользователя
current_user: Optional[User] = None


def auth_menu():
    """Меню аутентификации"""
    print("\n🔐 ВХОД В СИСТЕМУ")
    print("\n  1) Войти")
    print("  2) Регистрация")
    print("  3) Выход")
    
    choice = read_line("\nВыберите действие: ")
    
    if choice == "1":
        login()
    elif choice == "2":
        register()
    elif choice == "3":
        print("До свидания!")
        sys.exit(0)
    else:
        print("Неверная опция")


def login():
    """Вход в систему"""
    global current_user
    
    username = read_line("Имя пользователя: ")
    password = read_password("Пароль: ")
    
    db = get_db()
    try:
        user = get_user_by_username(db, username)
        
        if user is None:
            print("Неверное имя пользователя или пароль")
            return
        
        if check_password(password, user.password_hash):
            current_user = user
            print("Вход выполнен успешно!")
        else:
            print("Неверное имя пользователя или пароль")
    finally:
        db.close()


def register():
    """Регистрация нового пользователя"""
    username = read_line("Имя пользователя: ")
    password = read_password("Пароль: ")
    
    if len(password) < 8:
        print("Пароль должен быть не менее 8 символов")
        return
    
    try:
        password_hash = hash_password(password)
        
        db = get_db()
        try:
            create_user(db, username, password_hash)
            print("Регистрация успешна! Пожалуйста, войдите.")
        except Exception as e:
            print(f"Ошибка создания пользователя (имя может быть занято): {e}")
        finally:
            db.close()
    except Exception as e:
        print(f"Ошибка хеширования пароля: {e}")


def main_menu():
    """Главное меню приложения"""
    global current_user
    
    print(f"\n📁 Файловый менеджер | 👤 {current_user.username}")
    
    print("\n📂 Файлы и папки:")
    print("  1) Просмотр папки")
    print("  2) Создать файл")
    print("  3) Прочитать файл")
    print("  4) Удалить файл")
    print("  5) Копировать файл")
    print("  6) Переместить файл")
    
    print("\n📁 Управление папками:")
    print("  7) Создать папку")
    print("  8) Удалить папку")
    
    print("\n📋 JSON и XML:")
    print("  9) Создать JSON")
    print("  10) Прочитать JSON")
    print("  11) Создать XML")
    print("  12) Прочитать XML")
    
    print("\n📦 Архивы:")
    print("  13) Создать ZIP")
    print("  14) Распаковать ZIP")
    
    print("\n💾 Система:")
    print("  15) Информация о дисках")
    print("  0) Справка по путям")
    
    print("\n  16) 🚪 Выход")
    
    choice = read_line("\nВведите номер: ")
    
    db = get_db()
    try:
        handle_menu_choice(choice, db)
    except Exception as e:
        print(f"Ошибка: {e}")
        logger.exception("Ошибка обработки выбора меню")
    finally:
        db.close()


def handle_menu_choice(choice: str, db):
    """Обработка выбора пользователя в меню"""
    global current_user
    
    if choice == "0":
        show_help()
        return
    
    elif choice == "1":
        path = read_line("Путь (. для текущей): ")
        files = fs_ops.list_directory(path)
        for f in files:
            print(f"{f['name']}\t{f['size']} байт\t{'ПАПКА' if f['is_dir'] else 'ФАЙЛ'}")
        log_operation(db, "list_dir", current_user.id)
    
    elif choice == "2":
        path = read_line("Путь к файлу: ")
        content = read_line("Содержимое: ")
        fs_ops.write_file(path, content)
        print("✅ Файл создан")
        file_obj = create_file_metadata(db, path, len(content), path, current_user.id)
        log_operation(db, "write_file", current_user.id, file_obj.id)
    
    elif choice == "3":
        path = read_line("Путь: ")
        content = fs_ops.read_file(path)
        print("Содержимое:\n", content)
        log_operation(db, "read_file", current_user.id)
    
    elif choice == "4":
        path = read_line("Путь: ")
        fs_ops.delete_file(path)
        print("🗑️  Файл удален")
        log_operation(db, "delete_file", current_user.id)
    
    elif choice == "5":
        src = read_line("Откуда: ")
        dst = read_line("Куда: ")
        fs_ops.copy_file(src, dst)
        print("📋 Файл скопирован")
        log_operation(db, "copy_file", current_user.id)
    
    elif choice == "6":
        src = read_line("Откуда: ")
        dst = read_line("Куда: ")
        fs_ops.move_file(src, dst)
        print("📦 Файл перемещен")
        log_operation(db, "move_file", current_user.id)
    
    elif choice == "7":
        path = read_line("Имя папки: ")
        fs_ops.create_directory(path)
        print("📁 Папка создана")
        log_operation(db, "create_directory", current_user.id)
    
    elif choice == "8":
        path = read_line("Путь к папке: ")
        fs_ops.delete_directory(path)
        print("🗑️  Папка удалена")
        log_operation(db, "delete_directory", current_user.id)
    
    elif choice == "9":
        path = read_line("Путь: ")
        key = read_line("Ключ: ")
        val = read_line("Значение: ")
        data = {key: val}
        fs_struct.write_json(path, data)
        print("✅ JSON создан")
        log_operation(db, "write_json", current_user.id)
    
    elif choice == "10":
        path = read_line("Путь: ")
        data = fs_struct.read_json(path)
        print("Данные:", data)
        log_operation(db, "read_json", current_user.id)
    
    elif choice == "11":
        path = read_line("Путь: ")
        key = read_line("Ключ: ")
        val = read_line("Значение: ")
        data = {key: val}
        fs_struct.write_xml(path, data)
        print("✅ XML создан")
        log_operation(db, "write_xml", current_user.id)
    
    elif choice == "12":
        path = read_line("Путь: ")
        data = fs_struct.read_xml(path)
        print("Данные:", data)
        log_operation(db, "read_xml", current_user.id)
    
    elif choice == "13":
        src = read_line("Что архивировать: ")
        dst = read_line("Имя ZIP: ")
        fs_arch.create_zip(src, dst)
        print("📦 ZIP создан")
        log_operation(db, "create_zip", current_user.id)
    
    elif choice == "14":
        src = read_line("Путь к ZIP: ")
        dst = read_line("Куда распаковать: ")
        try:
            fs_arch.extract_zip(src, dst)
            print("📂 ZIP распакован")
            log_operation(db, "extract_zip", current_user.id)
        except fs_arch.ZipBombError as e:
            print(f"\n🚨 ZIP-БОМБА ОБНАРУЖЕНА!")
            print(f"⚠️  {e}")
            print(f"🛡️  Распаковка заблокирована")
            log_operation(db, "extract_zip_blocked", current_user.id)
    
    elif choice == "15":
        drives = fs_ops.list_drives()
        print("\n💾 Диски:", ", ".join(drives))
        log_operation(db, "list_drives", current_user.id)
    
    elif choice == "16":
        current_user = None
        print("\n👋 До свидания! Вы успешно вышли из системы.")
    
    else:
        print("Неверная опция")


def show_help():
    """Показывает справку по использованию путей"""
    print("\n📖 СПРАВКА ПО РАБОТЕ С ПУТЯМИ")
    print("\n🔒 Все файлы хранятся в защищенной директории (sandbox)")
    print("✅ Используйте ТОЛЬКО относительные пути")
    
    print("\n📝 ПРАВИЛЬНЫЕ ПРИМЕРЫ:")
    print("  .                    → текущая директория")
    print("  test.txt             → файл в корне")
    print("  docs/readme.md       → файл в поддиректории")
    print("  data/config.json     → JSON в папке data")
    
    print("\n💡 ПРАКТИЧЕСКИЕ ПРИМЕРЫ:")
    print("  Создать файл:    test.txt")
    print("  Создать папку:   documents")
    print("  Файл в папке:    documents/report.txt")
    
    print("\n⚠️  ЗАПРЕЩЕНО (защита от атак):")
    print("  ❌ /etc/passwd       → абсолютные пути")
    print("  ❌ ../../../         → выход за пределы sandbox")
    print("  ❌ /home/user/file   → системные файлы\n")


def main():
    """Главная функция приложения"""
    print("\n🛡️  БЕЗОПАСНЫЙ ФАЙЛОВЫЙ МЕНЕДЖЕР v1.0")
    print("Защита от основных уязвимостей\n")
    
    # Инициализация базы данных
    try:
        init_db()
    except Exception as e:
        logger.error(f"Не удалось инициализировать базу данных: {e}")
        sys.exit(1)
    
    # Показать справку при первом запуске
    show_help()
    
    # Главный цикл приложения
    while True:
        try:
            if current_user is None:
                auth_menu()
            else:
                main_menu()
        except KeyboardInterrupt:
            print("\n\nДо свидания!")
            sys.exit(0)
        except Exception as e:
            logger.exception("Неожиданная ошибка в главном цикле")
            print(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    main()

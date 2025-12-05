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
    print("\n" + "╔" + "═"*50 + "╗")
    print("║" + " "*15 + "🔐 АУТЕНТИФИКАЦИЯ" + " "*17 + "║")
    print("╠" + "═"*50 + "╣")
    print("║  [1] → Войти в систему" + " "*26 + "║")
    print("║  [2] → Создать новый аккаунт" + " "*20 + "║")
    print("║  [3] → Завершить работу" + " "*25 + "║")
    print("╚" + "═"*50 + "╝")
    
    choice = read_line("\n⚡ Ваш выбор: ")
    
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
    
    print("\n" + "╔" + "═"*58 + "╗")
    print("║" + " "*15 + f"📁 ФАЙЛОВЫЙ МЕНЕДЖЕР" + " "*22 + "║")
    print("║" + " "*15 + f"👤 Пользователь: {current_user.username}" + " "*(22-len(current_user.username)) + "║")
    print("╠" + "═"*58 + "╣")
    print("║  📂 РАБОТА С ФАЙЛАМИ" + " "*36 + "║")
    print("║    [1] Информация о дисках" + " "*30 + "║")
    print("║    [2] Просмотр содержимого папки" + " "*23 + "║")
    print("║    [3] Открыть и прочитать файл" + " "*25 + "║")
    print("║    [4] Создать/записать файл" + " "*28 + "║")
    print("║    [5] Удалить файл" + " "*37 + "║")
    print("║    [6] Скопировать файл" + " "*33 + "║")
    print("║    [7] Переместить файл" + " "*33 + "║")
    print("╠" + "─"*58 + "╣")
    print("║  📋 СТРУКТУРИРОВАННЫЕ ДАННЫЕ" + " "*28 + "║")
    print("║    [8] Прочитать JSON файл" + " "*30 + "║")
    print("║    [9] Создать JSON файл" + " "*32 + "║")
    print("║    [10] Прочитать XML файл" + " "*30 + "║")
    print("║    [11] Создать XML файл" + " "*32 + "║")
    print("╠" + "─"*58 + "╣")
    print("║  📦 АРХИВАЦИЯ" + " "*43 + "║")
    print("║    [12] Создать ZIP архив" + " "*31 + "║")
    print("║    [13] Распаковать ZIP архив" + " "*27 + "║")
    print("╠" + "─"*58 + "╣")
    print("║  📁 УПРАВЛЕНИЕ ПАПКАМИ" + " "*34 + "║")
    print("║    [14] Создать новую папку" + " "*29 + "║")
    print("║    [15] Удалить папку" + " "*35 + "║")
    print("╠" + "═"*58 + "╣")
    print("║  [0] ❓ Справка по использованию путей" + " "*18 + "║")
    print("║  [16] 🚪 Выйти из системы" + " "*32 + "║")
    print("╚" + "═"*58 + "╝")
    
    choice = read_line("\n⚡ Введите номер команды: ")
    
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
        drives = fs_ops.list_drives()
        print("\n💾 Доступные диски:", ", ".join(drives))
        log_operation(db, "list_drives", current_user.id)
    
    elif choice == "2":
        path = read_line("Путь (. для текущей директории): ")
        files = fs_ops.list_directory(path)
        for f in files:
            print(f"{f['name']}\t{f['size']} байт\t{'ПАПКА' if f['is_dir'] else 'ФАЙЛ'}")
        log_operation(db, "list_dir", current_user.id)
    
    elif choice == "3":
        path = read_line("Путь: ")
        content = fs_ops.read_file(path)
        print("Содержимое:\n", content)
        log_operation(db, "read_file", current_user.id)
    
    elif choice == "4":
        path = read_line("Путь к файлу (например: test.txt или docs/file.txt): ")
        content = read_line("Содержимое: ")
        fs_ops.write_file(path, content)
        print("✅ Файл успешно создан и сохранен!")
        file_obj = create_file_metadata(db, path, len(content), path, current_user.id)
        log_operation(db, "write_file", current_user.id, file_obj.id)
    
    elif choice == "5":
        path = read_line("Путь: ")
        fs_ops.delete_file(path)
        print("🗑️  Файл успешно удален")
        log_operation(db, "delete_file", current_user.id)
    
    elif choice == "6":
        src = read_line("Исходный путь: ")
        dst = read_line("Путь назначения: ")
        fs_ops.copy_file(src, dst)
        print("📋 Файл успешно скопирован")
        log_operation(db, "copy_file", current_user.id)
    
    elif choice == "7":
        src = read_line("Исходный путь: ")
        dst = read_line("Путь назначения: ")
        fs_ops.move_file(src, dst)
        print("📦 Файл успешно перемещен")
        log_operation(db, "move_file", current_user.id)
    
    elif choice == "8":
        path = read_line("Путь: ")
        data = fs_struct.read_json(path)
        print("Данные:", data)
        log_operation(db, "read_json", current_user.id)
    
    elif choice == "9":
        path = read_line("Путь: ")
        key = read_line("Ключ: ")
        val = read_line("Значение: ")
        data = {key: val}
        fs_struct.write_json(path, data)
        print("✅ JSON файл успешно создан")
        log_operation(db, "write_json", current_user.id)
    
    elif choice == "10":
        path = read_line("Путь: ")
        data = fs_struct.read_xml(path)
        print("Данные:", data)
        log_operation(db, "read_xml", current_user.id)
    
    elif choice == "11":
        path = read_line("Путь: ")
        key = read_line("Ключ: ")
        val = read_line("Значение: ")
        data = {key: val}
        fs_struct.write_xml(path, data)
        print("✅ XML файл успешно создан")
        log_operation(db, "write_xml", current_user.id)
    
    elif choice == "12":
        src = read_line("Исходная директория/файл: ")
        dst = read_line("Путь к ZIP: ")
        fs_arch.create_zip(src, dst)
        print("📦 ZIP архив успешно создан")
        log_operation(db, "create_zip", current_user.id)
    
    elif choice == "13":
        src = read_line("Путь к ZIP: ")
        dst = read_line("Директория назначения: ")
        fs_arch.extract_zip(src, dst)
        print("📂 ZIP архив успешно распакован")
        log_operation(db, "extract_zip", current_user.id)
    
    elif choice == "14":
        path = read_line("Имя новой директории (например: documents): ")
        fs_ops.create_directory(path)
        print("📁 Директория успешно создана")
        log_operation(db, "create_directory", current_user.id)
    
    elif choice == "15":
        path = read_line("Путь к директории: ")
        fs_ops.delete_directory(path)
        print("🗑️  Директория успешно удалена")
        log_operation(db, "delete_directory", current_user.id)
    
    elif choice == "16":
        current_user = None
        print("\n👋 До свидания! Вы успешно вышли из системы.")
    
    else:
        print("Неверная опция")


def show_help():
    """Показывает справку по использованию путей"""
    print("\n" + "╔" + "═"*68 + "╗")
    print("║" + " "*20 + "📖 СПРАВКА ПО РАБОТЕ С ПУТЯМИ" + " "*18 + "║")
    print("╠" + "═"*68 + "╣")
    print("║                                                                    ║")
    print("║  🔒 Все файлы хранятся в защищенной директории (sandbox)         ║")
    print("║  ✅ Используйте ТОЛЬКО относительные пути                         ║")
    print("║                                                                    ║")
    print("╠" + "─"*68 + "╣")
    print("║  📝 ПРАВИЛЬНЫЕ ПРИМЕРЫ:                                           ║")
    print("║                                                                    ║")
    print("║    .                    → текущая директория (корень sandbox)     ║")
    print("║    test.txt             → файл в корне                            ║")
    print("║    docs/readme.md       → файл в поддиректории                    ║")
    print("║    data/config.json     → JSON в папке data                       ║")
    print("║    projects/app/main.py → вложенные папки                         ║")
    print("║                                                                    ║")
    print("╠" + "─"*68 + "╣")
    print("║  💡 ПРАКТИЧЕСКИЕ ПРИМЕРЫ:                                         ║")
    print("║                                                                    ║")
    print("║    Создать файл:        test.txt                                  ║")
    print("║    Создать папку:       documents                                 ║")
    print("║    Файл в папке:        documents/report.txt                      ║")
    print("║    JSON файл:           settings/config.json                      ║")
    print("║                                                                    ║")
    print("╠" + "─"*68 + "╣")
    print("║  ⚠️  ЗАПРЕЩЕНО (защита от атак):                                  ║")
    print("║                                                                    ║")
    print("║    ❌ /etc/passwd        → абсолютные пути                        ║")
    print("║    ❌ ../../../          → выход за пределы sandbox               ║")
    print("║    ❌ /home/user/file    → системные файлы                        ║")
    print("║                                                                    ║")
    print("╚" + "═"*68 + "╝\n")


def main():
    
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

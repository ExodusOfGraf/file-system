"""Интернационализация (i18n) - поддержка нескольких языков"""

TRANSLATIONS = {
    'en': {
        'welcome': 'Welcome to Secure File Manager (Python)',
        'auth_menu': '--- Auth Menu ---',
        'login': 'Login',
        'register': 'Register',
        'exit': 'Exit',
        'select_option': 'Select option: ',
        'username': 'Username: ',
        'password': 'Password: ',
        'password_min_length': 'Password must be at least 8 characters',
        'registration_successful': 'Registration successful! Please login.',
        'error_creating_user': 'Error creating user (username might be taken): {}',
        'login_successful': 'Login successful!',
        'invalid_credentials': 'Invalid username or password',
        'main_menu': '--- Main Menu ---',
        'logged_in_as': 'Logged in as: {}',
        'list_drives': 'List Drives / System Info',
        'list_directory': 'List Directory',
        'read_file': 'Read File',
        'write_file': 'Write File',
        'delete_file': 'Delete File',
        'copy_file': 'Copy File',
        'move_file': 'Move File',
        'read_json': 'Read JSON',
        'write_json': 'Write JSON',
        'read_xml': 'Read XML',
        'write_xml': 'Write XML',
        'create_zip': 'Create ZIP',
        'extract_zip': 'Extract ZIP',
        'create_directory': 'Create Directory',
        'delete_directory': 'Delete Directory',
        'logout': 'Logout',
        'path': 'Path: ',
        'content': 'Content: ',
        'key': 'Key: ',
        'value': 'Value: ',
        'source_path': 'Source Path: ',
        'dest_path': 'Dest Path: ',
        'directory_path': 'Directory Path: ',
        'zip_path': 'Zip Path: ',
        'dest_dir': 'Dest Dir: ',
        'file_written': 'File written successfully',
        'file_deleted': 'File deleted',
        'file_copied': 'File copied',
        'file_moved': 'File moved',
        'json_written': 'JSON written',
        'xml_written': 'XML written',
        'zip_created': 'Zip created',
        'zip_extracted': 'Zip extracted',
        'directory_created': 'Directory created',
        'directory_deleted': 'Directory deleted',
        'logged_out': 'Logged out',
        'error': 'Error: {}',
        'invalid_option': 'Invalid option',
        'goodbye': 'Goodbye!',
        'input_empty': 'Input cannot be empty. Please try again.',
    },
    'ru': {
        'welcome': 'Добро пожаловать в Безопасный Файловый Менеджер (Python)',
        'auth_menu': '--- Меню Аутентификации ---',
        'login': 'Вход',
        'register': 'Регистрация',
        'exit': 'Выход',
        'select_option': 'Выберите опцию: ',
        'username': 'Имя пользователя: ',
        'password': 'Пароль: ',
        'password_min_length': 'Пароль должен быть не менее 8 символов',
        'registration_successful': 'Регистрация успешна! Пожалуйста, войдите.',
        'error_creating_user': 'Ошибка создания пользователя (имя может быть занято): {}',
        'login_successful': 'Вход выполнен успешно!',
        'invalid_credentials': 'Неверное имя пользователя или пароль',
        'main_menu': '--- Главное Меню ---',
        'logged_in_as': 'Вы вошли как: {}',
        'list_drives': 'Список дисков / Информация о системе',
        'list_directory': 'Список файлов в директории',
        'read_file': 'Прочитать файл',
        'write_file': 'Записать файл',
        'delete_file': 'Удалить файл',
        'copy_file': 'Копировать файл',
        'move_file': 'Переместить файл',
        'read_json': 'Прочитать JSON',
        'write_json': 'Записать JSON',
        'read_xml': 'Прочитать XML',
        'write_xml': 'Записать XML',
        'create_zip': 'Создать ZIP',
        'extract_zip': 'Извлечь ZIP',
        'create_directory': 'Создать директорию',
        'delete_directory': 'Удалить директорию',
        'logout': 'Выход',
        'path': 'Путь: ',
        'content': 'Содержимое: ',
        'key': 'Ключ: ',
        'value': 'Значение: ',
        'source_path': 'Исходный путь: ',
        'dest_path': 'Путь назначения: ',
        'directory_path': 'Путь к директории: ',
        'zip_path': 'Путь к ZIP: ',
        'dest_dir': 'Директория назначения: ',
        'file_written': 'Файл успешно записан',
        'file_deleted': 'Файл удален',
        'file_copied': 'Файл скопирован',
        'file_moved': 'Файл перемещен',
        'json_written': 'JSON записан',
        'xml_written': 'XML записан',
        'zip_created': 'ZIP создан',
        'zip_extracted': 'ZIP извлечен',
        'directory_created': 'Директория создана',
        'directory_deleted': 'Директория удалена',
        'logged_out': 'Вы вышли из системы',
        'error': 'Ошибка: {}',
        'invalid_option': 'Неверная опция',
        'goodbye': 'До свидания!',
        'input_empty': 'Ввод не может быть пустым. Попробуйте снова.',
    }
}

current_language = 'en'


def set_language(lang: str):
    """Устанавливает язык интерфейса"""
    global current_language
    if lang in TRANSLATIONS:
        current_language = lang
    else:
        current_language = 'en'


def t(key: str, *args) -> str:
    """
    Переводит ключ на текущий язык
    
    Args:
        key: Ключ перевода
        *args: Аргументы для форматирования строки
        
    Returns:
        Переведенная строка
    """
    text = TRANSLATIONS.get(current_language, TRANSLATIONS['en']).get(key, key)
    if args:
        return text.format(*args)
    return text

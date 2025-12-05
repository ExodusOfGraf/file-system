def read_line(prompt: str, allow_empty: bool = False) -> str:
    """
    Читает строку ввода от пользователя
    
    Args:
        prompt: Текст приглашения
        allow_empty: Разрешить пустой ввод
        
    Returns:
        Введенная строка (без пробелов по краям)
    """
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("Ввод не может быть пустым. Попробуйте снова.")


def read_password(prompt: str = "Password: ") -> str:
    """
    Читает пароль от пользователя (без отображения)
    
    Args:
        prompt: Текст приглашения
        
    Returns:
        Введенный пароль
    """
    import getpass
    return getpass.getpass(prompt)

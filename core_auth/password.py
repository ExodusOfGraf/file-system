import bcrypt


def hash_password(password: str) -> str:
    """
    Хеширует пароль с использованием bcrypt
    
    Args:
        password: Пароль в открытом виде
        
    Returns:
        Хешированный пароль в виде строки
    """
    salt = bcrypt.gensalt(rounds=14)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def check_password(password: str, hashed: str) -> bool:
    """
    Проверяет соответствие пароля хешу
    
    Args:
        password: Пароль в открытом виде
        hashed: Хешированный пароль
        
    Returns:
        True если пароль совпадает, иначе False
    """
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

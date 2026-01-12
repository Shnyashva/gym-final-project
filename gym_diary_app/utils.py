import re

def validate_date(date_str: str) -> bool:
    """Проверка даты YYYY-MM-DD"""
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", date_str))

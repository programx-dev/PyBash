from src.config import HISTORY_FILE


def add_to_history(command_line: str) -> None:
    """
    Добавляет строку команды в файл истории.
    """
    try:
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(command_line + "\n")
    except IOError:
        print(f"Предупреждение: не удалось записать в файл истории {HISTORY_FILE}")


def get_history(limit: int = 100) -> list[str]:
    """
    Получает последние N команд из файла истории.
    """
    if not HISTORY_FILE.exists():
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        return [line.strip() for line in lines[-limit:]]
    except IOError:
        print(f"Предупреждение: не удалось прочитать файл истории {HISTORY_FILE}")
        return []

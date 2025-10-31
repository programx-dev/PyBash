import shlex

from src.config import UNDO_FILE


def log_undoable_action(command_name: str, *args: str):
    """
    Записывает информацию для отмены действия в .undo файл.
    """
    try:
        # для обработки путей с пробелами (т.к. до этого кавычки убираются shelx)
        quoted_args = [shlex.quote(arg) for arg in args]

        log_entry = " ".join([command_name, *quoted_args])

        with open(UNDO_FILE, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")

    except IOError:
        print(f"Предупреждение: не удалось записать в файл отмены {UNDO_FILE}")


def get_last_undoable_action() -> tuple[str, list[str]] | None:
    """
    Читает и парсит последнюю непустую отменяемую команду из файла.
    """
    if not UNDO_FILE.exists() or UNDO_FILE.stat().st_size == 0:
        return None

    try:
        with open(UNDO_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in reversed(lines):
            last_line = line.strip()

            if last_line:
                parts = shlex.split(last_line)
                if parts:
                    return parts[0], parts[1:]

        return None

    except IOError:
        print(f"Предупреждение: не удалось прочитать файл отмены {UNDO_FILE}")
        return None
    except ValueError as e:
        print(
            f"Предупреждение: не удалось разобрать команду в файле отмены. Ошибка: {e}"
        )
        return None


def remove_last_undoable_action():
    """
    Удаляет последнюю строку из файла.
    """
    if not UNDO_FILE.exists():
        return

    try:
        with open(UNDO_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines:
            return

        with open(UNDO_FILE, "w", encoding="utf-8") as f:
            f.writelines(lines[:-1])

    except IOError:
        print(f"Предупреждение: не удалось обновить файл отмены {UNDO_FILE}")

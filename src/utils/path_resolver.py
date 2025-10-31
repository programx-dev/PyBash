from pathlib import Path

from src.exceptions import PathError


def resolve_path(path_str: str, current_working_directory: Path | None = None) -> Path:
    """
    Нормализирует путь, заданный строкой в абсолютный путь объект Path.
    Обрабатывает '~' (домашний каталог) и '.' / '..' (относительные пути).
    """
    try:
        if current_working_directory is None:
            current_working_directory = Path.cwd()

        if path_str.startswith("~"):
            resolved_path = Path(path_str).expanduser()
        else:
            resolved_path = Path(path_str)

        if not resolved_path.is_absolute():
            resolved_path = current_working_directory / resolved_path

        resolved_path = resolved_path.resolve()

        return resolved_path

    except Exception as e:
        raise PathError(f"Ошибка при разрешении пути '{path_str}': {e}")

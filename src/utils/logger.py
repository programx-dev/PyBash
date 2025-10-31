import logging
from pathlib import Path

LOG_FILE = Path("shell.log")


def setup_logging():
    """
    Настраивает логирование для оболочки.
    Создает файл shell.log и устанавливает базовый конфиг логов.
    """

    if LOG_FILE.exists():
        LOG_FILE.unlink()

    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.FileHandler(LOG_FILE)],
    )


def log_command(command: str, success: bool = True, error_message: str = ""):
    """
    Логирует выполнение команды.
    """
    if success:
        logging.info(f"{command} (Успешно)")
    else:
        logging.error(f"ERROR: {command} (Ошибка: {error_message})")

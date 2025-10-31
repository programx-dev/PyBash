import argparse
from abc import ABC, abstractmethod

from src.utils.output import CommandOutput


class HelpCalledException(Exception):
    """
    Исключение для индикации того, что была вызвана справка.
    """

    pass


class ArgumentErrorExit(Exception):
    """
    Вызывается при ошибках парсинга.
    """

    pass


class ArgParser(argparse.ArgumentParser):
    """
    Парсер аргументов, не завершает работу приложения при вызове справки.
    """

    def exit(self, status: int = 0, message: str | None = None):
        if status == 0:
            raise HelpCalledException()
        else:
            raise ArgumentErrorExit(message)

    def error(self, message: str):
        usage = self.format_usage()
        full_error_message = f"{usage}\n{self.prog}: error: {message}"
        raise ArgumentErrorExit(full_error_message)


class Command(ABC):
    """
    Абстрактный базовый класс для всех команд оболочки.
    """

    name: str
    help: str

    def __init__(self):
        self.parser = ArgParser(prog=self.name, description=self.help)
        self._setup_parser(self.parser)

    @abstractmethod
    def _setup_parser(self, parser: ArgParser):
        """
        Абстрактный метод для настройки парсера аргументов.
        """
        pass

    @abstractmethod
    def execute(self, args: list[str], output: CommandOutput):
        """
        Выполняет команду с заданными аргументами.
        """
        pass

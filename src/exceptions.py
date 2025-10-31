class CommandError(Exception):
    """Базовый класс для всех ошибок команд оболочки."""

    def __init__(self, message: str, command: str = "shell") -> None:
        super().__init__(message)
        self.command: str = command


class InvalidArgumentsError(CommandError):
    """Исключение для неправильных или неизвестных аргументов команды."""

    pass


class PathError(CommandError):
    """Исключение для ошибок, связанных с путями"""

    pass


class FileSystemError(CommandError):
    """Базовое исключение для общих ошибок файловой системы."""

    pass


class PermissionDeniedError(FileSystemError):
    """Исключение для ошибок, связанных с отсутствием прав доступа."""

    pass


class FileNotFoundError(PathError):
    """Исключение, когда файл или каталог не найден."""

    pass


class IsADirectoryError(PathError):
    """Исключение, когда ожидается файл, но найден каталог."""

    pass


class NotADirectoryError(PathError):
    """Исключение, когда ожидается каталог, но найден файл."""

    pass


class EmptyDirectoryError(FileSystemError):
    """Исключение, когда каталог пуст"""

    pass


class OperationNotAllowedError(FileSystemError):
    """Исключение для операций, которые запрещены"""

    pass


class ArchiveError(FileSystemError):
    """Базовое исключение для ошибок, связанных с архивами."""

    pass


class BadArchiveFormatError(ArchiveError):
    """Исключение, когда формат архива не распознан или поврежден."""

    pass

import os

from src.commands.base import (
    ArgumentErrorExit,
    Command,
    HelpCalledException,
    ArgParser,
)
from src.exceptions import (
    CommandError,
    FileSystemError,
    InvalidArgumentsError,
    PathError,
    PermissionDeniedError,
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path


class CdCommand(Command):
    """
    Реализует команду 'cd' для изменения текущего рабочего каталога.
    Поддерживает относительные и абсолютные пути, '..' и '~'.
    """

    name = "cd"
    help = "Изменяет текущий рабочий каталог."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument(
            "path",
            nargs="?",
            default="~",
            help="Путь к каталогу (по умолчанию: домашний каталог '~').",
        )

    def execute(self, args: list[str], output: CommandOutput):
        try:
            parsed_args = self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(str(e), command=self.name)

        try:
            target_path = resolve_path(parsed_args.path)

            if not target_path.exists():
                raise PathError(f"Каталог '{parsed_args.path}' не найден.")
            if not target_path.is_dir():
                raise PathError(f"'{parsed_args.path}' не является каталогом.")

            os.chdir(target_path)

        except (
            FileNotFoundError,
            NotADirectoryError,
            InvalidArgumentsError,
            FileSystemError,
        ) as e:
            raise e
        except PermissionError:
            raise PermissionDeniedError(
                f"Отказано в доступе к '{parsed_args.path}'.", command=self.name
            )
        except Exception as e:
            raise CommandError(
                f"Неизвестная ошибка при изменении каталога: {e}", command=self.name
            )

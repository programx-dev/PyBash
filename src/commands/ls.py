import stat
from datetime import datetime
from pathlib import Path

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
    NotADirectoryError,
    PathError,
    PermissionDeniedError,
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path


class LsCommand(Command):
    """
    Реализует команду 'ls'.
    """

    name = "ls"
    help = "Отображает список файлов и каталогов."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument(
            "path",
            nargs="?",
            default=".",
            help="Путь к файлу или каталогу для отображения (по умолчанию: текущий каталог).",
        )
        parser.add_argument(
            "-l",
            "--long",
            action="store_true",
            help="Использовать длинный формат вывода с подробной информацией.",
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
                raise PathError(f"Каталог или файл '{parsed_args.path}' не найден.")

            if not target_path.is_dir():
                self._print_item_info(target_path, parsed_args.long, output)
                return

            items = sorted(list(target_path.iterdir()), key=lambda p: p.name.lower())

            for item in items:
                self._print_item_info(item, parsed_args.long, output)

        except (
            InvalidArgumentsError,
            PathError,
            FileSystemError,
            NotADirectoryError,
            PermissionDeniedError,
        ) as e:
            raise e
        except PermissionError:
            raise PermissionDeniedError(
                f"Отказано в доступе к '{parsed_args.path}'.", command=self.name
            )
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)

    def _print_item_info(
        self, item_path: Path, long_format: bool, output: CommandOutput
    ):
        """
        Формирует и записывает в output информацию о файле или каталоге.
        """
        if long_format:
            try:
                stats = item_path.stat()
                permissions = stat.filemode(stats.st_mode)
                size = stats.st_size
                mod_time = datetime.fromtimestamp(stats.st_mtime).strftime(
                    "%Y-%m-%d %H:%M"
                )
                output.print(
                    f"{permissions} {size:10} {mod_time} {item_path.name}{'/' if item_path.is_dir() else ''}"
                )
            except Exception:
                output.print(
                    f"Не удалось получить подробную информацию для {item_path.name}"
                )
                output.print(f"  {item_path.name}{'/' if item_path.is_dir() else ''}")
        else:
            output.print(f"{item_path.name}{'/' if item_path.is_dir() else ''}")

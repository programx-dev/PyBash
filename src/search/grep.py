import re
from pathlib import Path

from src.commands.base import (
    ArgParser,
    ArgumentErrorExit,
    Command,
    HelpCalledException,
)
from src.exceptions import (
    CommandError,
    FileSystemError,
    InvalidArgumentsError,
    PathError,
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path


class GrepCommand(Command):
    """
    Реализует команду 'grep' для поиска строк, соответствующих шаблону в файлах.
    """

    name = "grep"
    help = "Ищет строки, соответствующие шаблону в файлах."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument(
            "-r",
            "--recursive",
            action="store_true",
            help="Выполнять поиск рекурсивно в каталогах.",
        )
        parser.add_argument(
            "-i",
            "--ignore-case",
            action="store_true",
            help="Игнорировать регистр символов при поиске.",
        )
        parser.add_argument("pattern", help="Шаблон для поиска (регулярное выражение).")
        parser.add_argument("path", help="Путь к файлу или каталогу для поиска.")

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
                raise PathError(f"Путь '{parsed_args.path}' не найден.")

            flags = re.IGNORECASE if parsed_args.ignore_case else 0
            compiled_pattern = re.compile(parsed_args.pattern, flags)

            if target_path.is_file():
                self._search_in_file(target_path, compiled_pattern, output)
            elif target_path.is_dir():
                if not parsed_args.recursive:
                    raise InvalidArgumentsError(
                        f"'{parsed_args.path}' является каталогом. Используйте '-r' для рекурсивного поиска.",
                        command=self.name,
                    )
                self._search_in_directory(
                    target_path, compiled_pattern, parsed_args.recursive, output
                )
            else:
                raise PathError(
                    f"Неподдерживаемый тип объекта по пути '{parsed_args.path}'."
                )

        except (InvalidArgumentsError, PathError, FileSystemError) as e:
            raise e
        except PermissionError:
            raise FileSystemError(f"Отказано в доступе к '{parsed_args.path}'.")
        except re.error as e:
            raise CommandError(f"Неверный регулярный шаблон: {e}")
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}")

    def _search_in_file(
        self, file_path: Path, pattern: re.Pattern, output: CommandOutput
    ):
        """
        Ищет совпадения шаблона в одном файле и выводит результаты.
        """
        try:
            with file_path.open("r", encoding="utf-8", errors="ignore") as f:
                for line_num, line in enumerate(f, 1):
                    if pattern.search(line):
                        output.print(f"{file_path}:{line_num}:{line.strip()}")
        except (UnicodeDecodeError, Exception):
            pass

    def _search_in_directory(
        self,
        directory_path: Path,
        pattern: re.Pattern,
        recursive: bool,
        output: CommandOutput,
    ):
        """
        Рекурсивно ищет совпадения шаблона во всех файлах каталога.
        """
        for item in directory_path.iterdir():
            if item.is_file():
                self._search_in_file(item, pattern, output)
            elif item.is_dir() and recursive:
                self._search_in_directory(item, pattern, recursive, output)

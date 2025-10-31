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
    PermissionDeniedError,
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path


class CatCommand(Command):
    """
    Реализует команду 'cat' для вывода содержимого файла в консоль.
    """

    name = "cat"
    help = "Выводит содержимое файла или файлов."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument(
            "files",
            nargs="+",
            help="Путь к одному или нескольким файлам для вывода.",
        )

    def execute(self, args: list[str], output: CommandOutput):
        try:
            parsed_args = self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(str(e), command=self.name)

        for file_path_str in parsed_args.files:
            try:
                target_file = resolve_path(file_path_str)

                if not target_file.exists():
                    raise PathError(f"Файл '{file_path_str}' не найден.")
                if target_file.is_dir():
                    raise PathError(
                        f"'{file_path_str}' является каталогом, а не файлом."
                    )

                with target_file.open("r", encoding="utf-8", errors="ignore") as f:
                    output.print(f.read(), end="")

            except (
                PathError,
                FileSystemError,
                FileNotFoundError,
                IsADirectoryError,
            ) as e:
                raise e
            except PermissionError:
                raise PermissionDeniedError(
                    f"Отказано в доступе к '{file_path_str}'.", command=self.name
                )
            except UnicodeDecodeError:
                raise FileSystemError(
                    f"Не удалось прочитать файл '{file_path_str}'. возможно, файл имеет неподдерживаемую кодировку.",
                    command=self.name,
                )
            except Exception as e:
                raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)

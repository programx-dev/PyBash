import shutil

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
    IsADirectoryError,
    OperationNotAllowedError,
    PathError,
    PermissionDeniedError,
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path
from src.utils.undo import log_undoable_action


class CpCommand(Command):
    """
    Реализует команду 'cp' для копирования файлов и каталогов.
    """

    name = "cp"
    help = "Копирует файл или каталог."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument(
            "-r",
            "--recursive",
            action="store_true",
            help="Скопировать каталог рекурсивно.",
        )
        parser.add_argument("source", help="Исходный файл или каталог.")
        parser.add_argument("destination", help="Целевой файл или каталог.")

    def execute(self, args: list[str], output: CommandOutput):
        try:
            parsed_args = self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(str(e), command=self.name)

        try:
            source_path = resolve_path(parsed_args.source)
            destination_path = resolve_path(parsed_args.destination)

            if not source_path.exists():
                raise PathError(f"Источник '{parsed_args.source}' не найден.")

            if destination_path.is_dir():
                final_dest = destination_path / source_path.name
            else:
                final_dest = destination_path

            parent_dir = final_dest.parent
            if not parent_dir.exists():
                raise PathError(
                    f"Невозможно создать '{final_dest.name}': родительский каталог '{parent_dir}' не существует."
                )
            if not parent_dir.is_dir():
                raise NotADirectoryError(
                    f"Невозможно создать '{final_dest.name}': путь '{parent_dir}' является файлом, а не каталогом."
                )

            if source_path.is_dir():
                if not parsed_args.recursive:
                    raise InvalidArgumentsError(
                        f"'{parsed_args.source}' является каталогом. Используйте '-r' для рекурсивного копирования.",
                        command=self.name,
                    )
                shutil.copytree(source_path, final_dest, dirs_exist_ok=True)
                output.print(
                    f"Каталог '{parsed_args.source}' успешно скопирован в '{final_dest}'."
                )
            else:
                shutil.copy2(source_path, final_dest)
                output.print(
                    f"Файл '{parsed_args.source}' успешно скопирован в '{final_dest}'."
                )

            log_undoable_action(self.name, str(final_dest))

        except (
            FileNotFoundError,
            InvalidArgumentsError,
            FileSystemError,
            IsADirectoryError,
            NotADirectoryError,
            OperationNotAllowedError,
            PathError,
        ) as e:
            raise e
        except shutil.Error as e:
            raise FileSystemError(f"Ошибка при копировании: {e}", command=self.name)
        except PermissionError:
            raise PermissionDeniedError(
                f"Отказано в доступе при копировании из '{parsed_args.source}' в '{parsed_args.destination}'.",
                command=self.name,
            )
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)

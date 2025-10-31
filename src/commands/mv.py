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
    NotADirectoryError,
    OperationNotAllowedError,
    PathError,
    PermissionDeniedError,
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path
from src.utils.undo import log_undoable_action


class MvCommand(Command):
    """
    Реализует команду 'mv' для перемещения или переименования файла/каталога.
    """

    name = "mv"
    help = "Перемещает или переименовывает файл/каталог."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument("source", help="Исходный файл или каталог.")
        parser.add_argument("destination", help="Целевой путь или каталог.")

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

            if not destination_path.is_dir():
                parent_dir = destination_path.parent
                if not parent_dir.exists():
                    raise PathError(
                        f"Невозможно переместить в '{destination_path}': родительский каталог '{parent_dir}' не существует."
                    )
                if not parent_dir.is_dir():
                    raise NotADirectoryError(
                        f"Невозможно переместить в '{destination_path}': путь '{parent_dir}' является файлом, а не каталогом."
                    )

            original_path_str = str(source_path)

            final_dest_str = shutil.move(original_path_str, str(destination_path))

            output.print(
                f"'{parsed_args.source}' успешно перемещен/переименован в '{final_dest_str}'."
            )

            log_undoable_action(self.name, final_dest_str, original_path_str)

        except (
            FileNotFoundError,
            InvalidArgumentsError,
            FileSystemError,
            NotADirectoryError,
            OperationNotAllowedError,
            PathError,
        ) as e:
            raise e
        except shutil.Error as e:
            raise FileSystemError(f"Ошибка при перемещении: {e}", command=self.name)
        except PermissionError:
            raise PermissionDeniedError(
                f"Отказано в доступе при перемещении '{parsed_args.source}' в '{parsed_args.destination}'.",
                command=self.name,
            )
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)

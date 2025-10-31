import zipfile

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
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path


class ZipCommand(Command):
    """
    Реализует команду 'zip' для создания ZIP-архива из каталога.
    """

    name = "zip"
    help = "Создает ZIP-архив из каталога."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument("source_folder", help="Каталог для архивации.")
        parser.add_argument("archive_name", help="Имя создаваемого ZIP-архива.")

    def execute(self, args: list[str], output: CommandOutput):
        try:
            parsed_args = self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(str(e), command=self.name)

        try:
            source_folder = resolve_path(parsed_args.source_folder)
            archive_path = resolve_path(parsed_args.archive_name)

            if not source_folder.exists():
                raise PathError(
                    f"Исходный каталог '{parsed_args.source_folder}' не найден."
                )
            if not source_folder.is_dir():
                raise InvalidArgumentsError(
                    f"'{parsed_args.source_folder}' не является каталогом.",
                    command=self.name,
                )

            if not archive_path.parent.exists():
                raise PathError(
                    f"Родительский каталог для архива '{parsed_args.archive_name}' не существует."
                )

            with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zip_f:
                for item in source_folder.rglob("*"):
                    arcname = item.relative_to(source_folder.parent)
                    zip_f.write(item, arcname)

            output.print(
                f"Каталог '{parsed_args.source_folder}' успешно заархивирован в '{parsed_args.archive_name}'."
            )

        except (InvalidArgumentsError, PathError, FileSystemError) as e:
            raise e
        except PermissionError:
            raise FileSystemError(
                f"Отказано в доступе при создании архива '{parsed_args.archive_name}'.",
                command=self.name,
            )
        except zipfile.BadZipFile as e:
            raise FileSystemError(
                f"Ошибка при создании ZIP-архива: {e}", command=self.name
            )
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)


class UnzipCommand(Command):
    """
    Реализует команду 'unzip' для распаковки ZIP-архива.
    """

    name = "unzip"
    help = (
        "Распаковывает ZIP-архив."
    )

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument("archive_name", help="Путь к ZIP-архиву для распаковки.")
        parser.add_argument(
            "-d",
            "--directory",
            default=".",
            help="Каталог для распаковки (по умолчанию: текущий).",
        )

    def execute(self, args: list[str], output: CommandOutput):
        try:
            parsed_args = self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(str(e), command=self.name)

        try:
            archive_path = resolve_path(parsed_args.archive_name)
            destination_dir = resolve_path(parsed_args.directory)

            if not destination_dir.exists() or not destination_dir.is_dir():
                raise PathError(
                    f"Каталог назначения '{parsed_args.directory}' не существует или не является каталогом."
                )

            if not archive_path.is_file():
                raise PathError(
                    f"'{parsed_args.archive_name}' не найден или не является файлом."
                )
            if not zipfile.is_zipfile(archive_path):
                raise InvalidArgumentsError(
                    f"Файл '{parsed_args.archive_name}' не является действительным ZIP-архивом.",
                    command=self.name,
                )

            with zipfile.ZipFile(archive_path, "r") as zip_f:
                zip_f.extractall(destination_dir)
            output.print(
                f"Архив '{parsed_args.archive_name}' успешно распакован в '{parsed_args.directory}'."
            )

        except (InvalidArgumentsError, PathError, FileSystemError) as e:
            raise e
        except PermissionError:
            raise FileSystemError(
                f"Отказано в доступе при распаковке в '{parsed_args.directory}'.",
                command=self.name,
            )
        except zipfile.BadZipFile:
            raise FileSystemError(
                f"Ошибка: Архив '{parsed_args.archive_name}' поврежден или имеет неверный формат.",
                command=self.name,
            )
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)

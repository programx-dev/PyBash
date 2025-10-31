import tarfile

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


class TarCommand(Command):
    """
    Реализует команду 'tar' для создания TAR.GZ архива из каталога.
    """

    name = "tar"
    help = (
        "Создает TAR.GZ архив из каталога."
    )

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument("source_folder", help="Каталог для архивации.")
        parser.add_argument("archive_name", help="Имя создаваемого TAR.GZ-архива.")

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

            if not source_folder.is_dir():
                raise InvalidArgumentsError(
                    f"'{parsed_args.source_folder}' не является каталогом.",
                    command=self.name,
                )

            if not archive_path.parent.exists():
                raise PathError(
                    f"Родительский каталог для архива '{parsed_args.archive_name}' не существует."
                )

            with tarfile.open(archive_path, "w:gz") as tar_f:
                tar_f.add(source_folder, arcname=source_folder.name)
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
        except tarfile.TarError as e:
            raise FileSystemError(
                f"Ошибка при создании TAR.GZ архива: {e}", command=self.name
            )
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)


class UntarCommand(Command):
    """
    Реализует команду 'untar' для распаковки TAR.GZ архива.
    """

    name = "untar"
    help = "Распаковывает TAR.GZ архив."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument("archive_name", help="Путь к TAR.GZ-архиву для распаковки.")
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

            if not destination_dir.is_dir():
                raise InvalidArgumentsError(
                    f"Путь назначения '{parsed_args.directory}' не является каталогом.",
                    command=self.name,
                )

            if not archive_path.is_file():
                raise PathError(
                    f"Архив '{parsed_args.archive_name}' не найден или не является файлом."
                )

            with tarfile.open(archive_path, "r:gz") as tar_f:
                tar_f.extractall(destination_dir, filter='tar')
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
        except tarfile.ReadError:
            raise FileSystemError(
                f"Ошибка: Архив '{parsed_args.archive_name}' поврежден или имеет неверный формат.",
                command=self.name,
            )
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка: {e}", command=self.name)

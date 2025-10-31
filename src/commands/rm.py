import shutil
import time

from src.commands.base import (
    ArgParser,
    ArgumentErrorExit,
    Command,
    HelpCalledException,
)
from src.config import TRASH_DIR
from src.exceptions import (
    CommandError,
    FileNotFoundError,
    InvalidArgumentsError,
    OperationNotAllowedError,
    PermissionDeniedError,
)
from src.utils.output import CommandOutput
from src.utils.path_resolver import resolve_path
from src.utils.undo import log_undoable_action


class RmCommand(Command):
    """
    Реализует команду 'rm', которая перемещает файлы и каталоги в корзину.
    """

    name = "rm"
    help = "Перемещает файл или каталог в корзину (.trash)."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument(
            "-r",
            "--recursive",
            action="store_true",
            help="Разрешить рекурсивное перемещение каталогов в корзину.",
        )
        parser.add_argument(
            "-f",
            "--force",
            action="store_true",
            help="Пропустить запрос на подтверждение при рекурсивном перемещении.",
        )
        parser.add_argument(
            "path", help="Путь к файлу или каталогу для перемещения в корзину."
        )

    def execute(self, args: list[str], output: CommandOutput):
        """
        Создается уникальное имя в корзине за счёт добавления времени.
        """
        try:
            parsed_args = self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(str(e), command=self.name)

        try:
            target_path = resolve_path(parsed_args.path)
            resolved_target = target_path.resolve()

            if not target_path.exists():
                raise FileNotFoundError(
                    f"Цель '{parsed_args.path}' не найдена.", command=self.name
                )

            if resolved_target == TRASH_DIR.resolve():
                raise OperationNotAllowedError(
                    "Нельзя удалить саму корзину.", command=self.name
                )

            if resolved_target.parent == resolved_target:
                raise OperationNotAllowedError(
                    "Удаление корневого каталога запрещено.", command=self.name
                )

            if target_path.is_dir() and not parsed_args.recursive:
                raise InvalidArgumentsError(
                    f"'{parsed_args.path}' является каталогом. Используйте '-r' для перемещения в корзину.",
                    command=self.name,
                )

            if target_path.is_dir() and not parsed_args.force:
                confirm = (
                    input(
                        f"Вы уверены, что хотите переместить '{parsed_args.path}' и все его содержимое в корзину? (Y/n): "
                    )
                    .strip()
                    .lower()
                )
                if confirm != "y":
                    output.print("Операция отменена.")
                    return

            timestamp = int(time.time())
            trash_destination_name = f"{target_path.name}_{timestamp}"
            trash_path = TRASH_DIR / trash_destination_name

            shutil.move(str(target_path), str(trash_path))

            log_undoable_action(self.name, str(target_path), str(trash_path))

            output.print(
                f"Объект '{parsed_args.path}' перемещен в корзину как '{trash_destination_name}'."
            )

        except (
            FileNotFoundError,
            InvalidArgumentsError,
            OperationNotAllowedError,
        ) as e:
            raise e
        except PermissionError:
            raise PermissionDeniedError(
                f"Отказано в доступе для '{parsed_args.path}'.", command=self.name
            )
        except Exception as e:
            raise CommandError(f"Произошла неизвестная ошибка: {e}", command=self.name)

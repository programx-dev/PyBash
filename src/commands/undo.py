import os
import shutil
from pathlib import Path

from src.commands.base import (
    ArgParser,
    ArgumentErrorExit,
    Command,
    HelpCalledException,
)
from src.exceptions import CommandError, FileSystemError, InvalidArgumentsError
from src.utils.output import CommandOutput
from src.utils.undo import get_last_undoable_action, remove_last_undoable_action


class UndoCommand(Command):
    """
    Реализует команду 'undo' для отмены последней обратимой операции.
    """

    name = "undo"
    help = "Отменяет последнюю обратимую команду (cp, mv, или rm)."

    def _setup_parser(self, parser: ArgParser):
        pass

    def execute(self, args: list[str], output: CommandOutput):
        try:
            self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(
                f"Команда 'undo' не принимает аргументов. {e}", command=self.name
            )

        last_action = get_last_undoable_action()

        if last_action is None:
            output.print("Нечего отменять.")
            return

        command_name, undo_args = last_action

        try:
            if command_name == "cp":
                self._undo_cp(undo_args, output)
            elif command_name == "mv":
                self._undo_mv(undo_args, output)
            elif command_name == "rm":
                self._undo_rm(undo_args, output)
            else:
                output.print(
                    f"Команда '{command_name}' необратима. Запись об отмене удалена."
                )
                remove_last_undoable_action()
                return

            remove_last_undoable_action()
            output.print("Последнее действие успешно отменено.")

        except (OSError, shutil.Error) as e:
            raise FileSystemError(f"Ошибка при отмене действия: {e}", command=self.name)
        except Exception as e:
            raise CommandError(f"Неизвестная ошибка при отмене: {e}", command=self.name)

    def _undo_cp(self, undo_args: list[str], output: CommandOutput):
        """
        Отмена cp: удаление созданного файла/каталога.
        """
        path_to_remove_str = undo_args[0]
        path_to_remove = Path(path_to_remove_str)

        output.print(f"Отмена 'cp': удаление '{path_to_remove_str}'...")
        if not path_to_remove.exists():
            output.print(
                f"Предупреждение: '{path_to_remove_str}' уже не существует. Отмена не требуется."
            )
            return

        if path_to_remove.is_dir():
            shutil.rmtree(path_to_remove)
        else:
            os.remove(path_to_remove)

    def _undo_mv(self, undo_args: list[str], output: CommandOutput):
        """
        Отмена mv: перемещение объекта обратно.
        """
        source_str, dest_str = undo_args[0], undo_args[1]
        output.print(
            f"Отмена 'mv': перемещение '{source_str}' обратно в '{dest_str}'..."
        )
        shutil.move(source_str, dest_str)

    def _undo_rm(self, undo_args: list[str], output: CommandOutput):
        """
        Отмена rm: восстановление из корзины.
        """
        original_path_str, trash_path_str = undo_args[0], undo_args[1]
        output.print(f"Отмена 'rm': восстановление '{original_path_str}' из корзины...")
        shutil.move(trash_path_str, original_path_str)

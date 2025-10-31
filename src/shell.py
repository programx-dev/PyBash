import shlex

from src.archive.tar_commands import TarCommand, UntarCommand
from src.archive.zip_commands import UnzipCommand, ZipCommand
from src.commands.base import Command
from src.commands.cat import CatCommand
from src.commands.cd import CdCommand
from src.commands.cp import CpCommand
from src.commands.history import HistoryCommand
from src.commands.ls import LsCommand
from src.commands.mv import MvCommand
from src.commands.rm import RmCommand
from src.commands.undo import UndoCommand
from src.config import HISTORY_FILE, TRASH_DIR, UNDO_FILE
from src.exceptions import (
    CommandError,
    FileSystemError,
    InvalidArgumentsError,
    PathError,
)
from src.search.grep import GrepCommand
from src.utils.history import add_to_history
from src.utils.logger import log_command, setup_logging
from src.utils.output import CommandOutput
from src.utils.prompt import get_prompt


class Shell:
    """
    Основной класс оболочки, который управляет командами и взаимодействием с пользователем.
    """

    def __init__(self):
        self.commands: dict[str, Command] = {}
        self.current_command_line: str = ""
        self._setup_environment()
        self._register_commands()
        setup_logging()

    def _setup_environment(self):
        """
        Настраивает окружение: создает папку .trash и файлы .history, .undo
        в корневой директории проекта (если они не существуют).
        """
        TRASH_DIR.mkdir(exist_ok=True)
        HISTORY_FILE.touch(exist_ok=True)
        UNDO_FILE.touch(exist_ok=True)

    def register_command(self, cmd_instance: Command):
        """
        Регистрирует команду в оболочку.
        """
        self.commands[cmd_instance.name] = cmd_instance

    def _register_commands(self):
        """
        Регистрирует все написанные команды.
        """
        self.register_command(HistoryCommand())
        self.register_command(UndoCommand())
        self.register_command(LsCommand())
        self.register_command(CdCommand())
        self.register_command(CatCommand())
        self.register_command(CpCommand())
        self.register_command(MvCommand())
        self.register_command(RmCommand())
        self.register_command(GrepCommand())
        self.register_command(ZipCommand())
        self.register_command(UnzipCommand())
        self.register_command(TarCommand())
        self.register_command(UntarCommand())

    def _parse_input(self, command_line: str) -> tuple[str, list[str]]:
        """
        Разделяет введеную строку на команду, флаги и параметры.
        Также обрабатывает кавычки.
        """
        try:
            parts = shlex.split(command_line)
            return (parts[0], parts[1:]) if parts else ("", [])
        except ValueError as e:
            raise InvalidArgumentsError(
                f"Ошибка парсинга команды: {e}.",
                command="shell_parser",
            )

    def run(self):
        """
        Запускает основной цикл обработки команд оболочки.
        """
        print("Добро пожаловать в командную оболочку!")
        print(
            "Введите 'help' для списка команд, 'help <command>' для справки по команде или 'exit' для выхода."
        )

        while True:
            try:
                user_input = input(get_prompt())

                self.current_command_line = user_input

                if not user_input:
                    continue

                add_to_history(user_input)

                command_name, args = self._parse_input(user_input)

                if command_name.lower() == "exit":
                    print("До свидания!")
                    log_command("exit", success=True)
                    break
                elif command_name.lower() == "help":
                    self._handle_help_command(args)
                else:
                    command_output = self.execute_command(command_name, args)
                    if command_output:
                        print(command_output)

            except InvalidArgumentsError as e:
                print(f"Ошибка: {e}")
                log_command(
                    self.current_command_line, success=False, error_message=str(e)
                )
            except KeyboardInterrupt:
                print("\nВыход из оболочки.")
                log_command(
                    self.current_command_line,
                    success=True,
                    error_message="Прерывание по Ctrl+C",
                )
                break
            except Exception as e:
                print(f"Непредвиденная ошибка оболочки: {e}")
                log_command(
                    self.current_command_line,
                    success=False,
                    error_message=f"Непредвиденная ошибка: {e}",
                )

    def execute_command(self, command_name: str, args: list[str]) -> str:
        """
        Находит и выполняет команду, возвращая её вывод.
        """
        command = self.commands.get(command_name)
        output_handler = CommandOutput()

        if not command:
            msg = f"Ошибка: Команда '{command_name}' не найдена. Введите 'help' для списка команд."
            log_command(
                self.current_command_line,
                success=False,
                error_message="Команда не найдена",
            )
            output_handler.print(msg)
            return output_handler.get_output()

        try:
            command.execute(args, output_handler)
            log_command(self.current_command_line, success=True)
        except (InvalidArgumentsError, CommandError, PathError, FileSystemError) as e:
            error_msg = f"Ошибка команды '{command_name}': {e}"
            output_handler.print(error_msg)
            log_command(self.current_command_line, success=False, error_message=str(e))
        except Exception as e:
            error_msg = (
                f"Неизвестная ошибка при выполнении команды '{command_name}': {e}"
            )
            output_handler.print(error_msg)
            log_command(
                self.current_command_line,
                success=False,
                error_message=f"Неизвестная ошибка: {e}",
            )

        return output_handler.get_output()

    def _handle_help_command(self, args: list[str]):
        """
        Обрабатывает команду help.
        """
        if not args:
            self._show_general_help()
            log_command("help", success=True)
        else:
            self._show_command_help(args[0])

    def _show_general_help(self):
        """
        Отображает общий список всех доступных команд.
        """
        print("\nДоступные команды:")
        for name, cmd_obj in sorted(self.commands.items()):
            short_help = cmd_obj.help.split("\n")[0]
            print(f"  {name:<10} - {short_help}")
        print("  help       - Отображает эту справку.")
        print("  exit       - Выход из оболочки.")
        print(
            "\nИспользуйте 'help <command>' для получения подробной информации о команде."
        )
        print("─" * 50)

    def _show_command_help(self, command_name: str):
        """
        Отображает справку для конкретной команды.
        """
        if command_name in self.commands:
            output = self.execute_command(command_name, ["--help"])
            if output:
                print(output)
        else:
            print(f"Ошибка: Команда '{command_name}' не найдена.")

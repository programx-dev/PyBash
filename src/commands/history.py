from src.commands.base import (
    ArgumentErrorExit,
    Command,
    HelpCalledException,
    ArgParser,
)
from src.exceptions import InvalidArgumentsError
from src.utils.history import get_history
from src.utils.output import CommandOutput


class HistoryCommand(Command):
    """
    Реализует команду 'history' для вывода истории команд.
    """

    name = "history"
    help = "Показывает последние N введенных команд."

    def _setup_parser(self, parser: ArgParser):
        parser.add_argument(
            "count",
            nargs="?",
            type=int,
            default=100,
            help="Количество последних команд для вывода (по умолчанию: 100).",
        )

    def execute(self, args: list[str], output: CommandOutput):
        try:
            parsed_args = self.parser.parse_args(args)
        except HelpCalledException:
            return
        except ArgumentErrorExit as e:
            raise InvalidArgumentsError(str(e), command=self.name)

        if parsed_args.count <= 0:
            raise InvalidArgumentsError(
                "Количество команд должно быть положительным числом.", command=self.name
            )

        history_lines = get_history(limit=parsed_args.count)
        if not history_lines:
            output.print("История команд пуста.")
            return

        start_num = 1
        for line in history_lines:
            output.print(f" {start_num:>4}  {line}")
            start_num += 1

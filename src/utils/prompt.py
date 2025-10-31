from pathlib import Path


class Colors:
    """
    Хранит ANSI escape-коды для стилизации текста в терминале.
    """

    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    MAGENTA = "\033[95m"

    BG_BLUE = "\033[44m"
    BG_GREEN = "\033[42m"

    ENDC = "\033[0m"


def colorize(text: str, color: str) -> str:
    """
    Оборачивает текст в ANSI-коды для цвета, сброс стиля в конце.
    """
    return f"{color}{text}{Colors.ENDC}"


def get_prompt() -> str:
    """
    Формирует и возвращает стилизованную строку приглашения для ввода команды.
    """
    current_dir = Path.cwd()
    path_str = str(current_dir)

    top_line_prefix = "╭─"
    bottom_line_prefix = "╰─❯"

    colored_top_prefix = colorize(top_line_prefix, Colors.BLUE)
    colored_path = colorize(path_str, Colors.CYAN)
    colored_bottom_prefix = colorize(bottom_line_prefix, Colors.BLUE)

    prompt = f"\n{colored_top_prefix} {colored_path}\n{colored_bottom_prefix} "

    return prompt

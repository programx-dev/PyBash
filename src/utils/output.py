class CommandOutput:
    """
    Класс для управления выводом команд.
    Заменяет обычный print(), чтобы с выводом команд можно было работать.
    """

    def __init__(self):
        self._buffer: str = ""

    def print(self, message: object = "", end: str = "\n"):
        """
        Добавляет сообщение в буфер (строка) вывода с указанным окончанием.
        """
        self._buffer += str(message) + end

    def get_output(self) -> str:
        """
        Возвращает весь собранный вывод в виде одной строки.
        """
        if self._buffer.endswith("\n"):
            return self._buffer[:-1]
        return self._buffer

    def clear(self):
        """
        Очищает буфер вывода.
        """
        self._buffer = ""

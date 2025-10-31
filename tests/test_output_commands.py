import re


class TestOutputCommands:
    """
    Тесты команд ('ls', 'cat'), не меняющие файлы, но выводящие полезную информацию на экран.
    """

    def test_ls_simple(self, shell_instance, test_env):
        """
        Тестирует 'ls' и проверяет соответствие содержимого каталога.
        """
        output = shell_instance.execute_command("ls", ["."])

        expected_items = {
            p.name + ("/" if p.is_dir() else "") for p in test_env.iterdir()
        }
        actual_items = {line.strip() for line in output.splitlines() if line.strip()}

        assert actual_items == expected_items

    def test_ls_long_format(self, shell_instance, test_env):
        """
        Тестирует 'ls -l' и проверяет формат вывода с помощью.
        """
        file_to_check = "top_level_file.txt"
        file_content = "Top level content"
        expected_size = len(file_content.encode("utf-8"))

        output = shell_instance.execute_command("ls", ["-l", file_to_check])

        pattern = re.compile(
            rf"^-rw-r--r--\s+{expected_size}\s+\d{{4}}-\d{{2}}-\d{{2}}\s\d{{2}}:\d{{2}}\s+{re.escape(file_to_check)}$"
        )

        assert pattern.match(output.strip()), (
            f"Вывод '{output.strip()}' не соответствует ожидаемому формату"
        )

    def test_ls_non_existent(self, shell_instance, test_env):
        """
        Тестирует 'ls' на несуществующем файле.
        """
        output = shell_instance.execute_command("ls", ["no_such_file.txt"])
        assert "не найден" in output.lower()

    def test_cat_single_file(self, shell_instance, test_env):
        """
        Тестирует 'cat' для одного файла.
        """
        output = shell_instance.execute_command("cat", ["dir_with_files/file1.txt"])
        assert output == "Hello World"

    def test_cat_multiple_files(self, shell_instance, test_env):
        """
        Тестирует 'cat' для нескольких файлов.
        """
        output = shell_instance.execute_command(
            "cat", ["dir_with_files/file1.txt", "dir_with_files/file2.log"]
        )
        assert output == "Hello WorldSome log data"

    def test_cat_is_directory_error(self, shell_instance, test_env):
        """
        Тестирует ошибку 'cat' при передаче каталога.
        """
        output = shell_instance.execute_command("cat", ["empty_dir"])
        assert "является каталогом" in output.lower()

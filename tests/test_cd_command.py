from pathlib import Path


class TestCdCommand:
    """
    Тесты команды 'cd'
    """

    def test_cd_changes_directory(self, shell_instance, test_env):
        """
        Тестирует успешный переход в другой каталог.
        """
        start_dir = Path.cwd()
        target_dir_name = "dir_with_files"

        shell_instance.execute_command("cd", [target_dir_name])

        assert Path.cwd() == start_dir / target_dir_name

    def test_cd_parent_directory(self, shell_instance, test_env):
        """
        Тестирует переход в родительский каталог 'cd ..'.
        """
        start_dir = Path.cwd()

        shell_instance.execute_command("cd", ["dir_with_files"])
        assert Path.cwd() != start_dir

        shell_instance.execute_command("cd", [".."])
        assert Path.cwd() == start_dir

    def test_cd_non_existent_directory_error(self, shell_instance, test_env):
        """
        Тестирует ошибку при переходе в несуществующий каталог.
        """
        start_dir = Path.cwd()

        output = shell_instance.execute_command("cd", ["no_such_dir"])

        assert "не найден" in output.lower()

        assert Path.cwd() == start_dir

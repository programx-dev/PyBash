from src.config import HISTORY_FILE, TRASH_DIR, UNDO_FILE


class TestHistoryUndo:
    """
    Тесты команд истории 'history' и отмены для ('cp', 'mv', 'rm')
    """

    def test_history_empty(self, shell_instance, test_env):
        """
        Тестирует вывод history.
        """
        output = shell_instance.execute_command("history", [])
        assert "история команд пуста" in output.lower()

    def test_history_with_content(self, shell_instance, test_env):
        """
        Тестирует вывод history с заданным количеством и проверяет точное совпадение.
        """
        history_content = "line 1\nline 2\nline 3\n"
        HISTORY_FILE.write_text(history_content, encoding="utf-8")

        output = shell_instance.execute_command("history", ["2"])
        expected_output_lines = [
            "    1  line 2",
            "    2  line 3",
        ]
        actual_output_lines = output.splitlines()

        assert actual_output_lines == expected_output_lines

    def test_undo_cp(self, shell_instance, test_env):
        """
        Тестирует отмену команды cp.
        """
        source = "top_level_file.txt"
        dest = "copied_file.txt"
        dest_path = test_env / dest

        shell_instance.execute_command("cp", [source, dest])
        assert dest_path.exists()
        assert "cp" in UNDO_FILE.read_text(encoding="utf-8")

        output = shell_instance.execute_command("undo", [])
        assert "успешно отменено" in output.lower()
        assert not dest_path.exists()
        assert UNDO_FILE.read_text(encoding="utf-8") == ""

    def test_undo_mv(self, shell_instance, test_env):
        """
        Тестирует отмену команды mv.
        """
        source = "top_level_file.txt"
        dest = "renamed_file.txt"
        source_path = test_env / source
        dest_path = test_env / dest

        shell_instance.execute_command("mv", [source, dest])
        assert not source_path.exists()
        assert dest_path.exists()

        output = shell_instance.execute_command("undo", [])
        assert "успешно отменено" in output.lower()
        assert source_path.exists()
        assert not dest_path.exists()

    def test_undo_rm(self, shell_instance, test_env):
        """
        Тестирует отмену команды rm.
        """
        source = "top_level_file.txt"
        source_path = test_env / source

        shell_instance.execute_command("rm", [source])
        assert not source_path.exists()
        assert len(list(TRASH_DIR.iterdir())) == 1

        output = shell_instance.execute_command("undo", [])
        assert "успешно отменено" in output.lower()
        assert source_path.exists()
        assert len(list(TRASH_DIR.iterdir())) == 0

    def test_undo_empty(self, shell_instance, test_env):
        """
        Тестирует undo, когда отменять нечего.
        """
        output = shell_instance.execute_command("undo", [])
        assert "нечего отменять" in output.lower()

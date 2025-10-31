import shutil

from src.config import TRASH_DIR, UNDO_FILE


class TestFileOperations:
    """
    Тесты команд, меняющих файлы или файловую структуру ('cp', 'mv', 'rm')
    """

    def test_cp_file(self, shell_instance, test_env):
        """
        Тестирует копирование файла.
        """
        source = "top_level_file.txt"
        dest_dir = "empty_dir"
        dest_file = test_env / dest_dir / source

        output = shell_instance.execute_command("cp", [source, dest_dir])

        assert "успешно скопирован" in output.lower()
        assert dest_file.exists()
        assert dest_file.read_text(encoding="utf-8") == "Top level content"

    def test_cp_directory_recursively(self, shell_instance, test_env):
        """
        Тестирует рекурсивное копирование каталога.
        """
        source = "dir_with_files"
        dest = "empty_dir/new_name"
        dest_dir = test_env / dest

        output = shell_instance.execute_command("cp", ["-r", source, dest])

        assert "успешно скопирован" in output.lower()
        assert dest_dir.is_dir()
        assert (dest_dir / "file1.txt").exists()
        assert (dest_dir / "file2.log").read_text(encoding="utf-8") == "Some log data"

    def test_cp_directory_without_r_flag_error(self, shell_instance, test_env):
        """
        Тестирует ошибку копирования каталога без флага -r.
        """
        output = shell_instance.execute_command("cp", ["dir_with_files", "empty_dir"])

        assert "является каталогом" in output.lower()
        assert "используйте '-r'" in output.lower()

    def test_mv_file_rename(self, shell_instance, test_env):
        """
        Тестирует переименование файла с помощью mv.
        """
        source = test_env / "top_level_file.txt"
        dest = test_env / "renamed_file.txt"

        assert source.exists()
        assert not dest.exists()

        output = shell_instance.execute_command("mv", [str(source), str(dest)])

        assert "успешно перемещен" in output.lower()

        assert not source.exists()
        assert dest.exists()
        assert dest.read_text(encoding="utf-8") == "Top level content"

    def test_rm_file(self, shell_instance, test_env):
        """
        Тестирует перемещение в корзину.
        """
        file_to_remove = test_env / "top_level_file.txt"
        assert file_to_remove.exists()

        if TRASH_DIR.exists():
            shutil.rmtree(TRASH_DIR)
        TRASH_DIR.mkdir()
        UNDO_FILE.write_text("")

        output = shell_instance.execute_command("rm", [str(file_to_remove)])

        assert "перемещен в корзину" in output.lower()

        assert not file_to_remove.exists()
        assert len(list(TRASH_DIR.iterdir())) > 0
        assert "rm" in UNDO_FILE.read_text(encoding="utf-8")

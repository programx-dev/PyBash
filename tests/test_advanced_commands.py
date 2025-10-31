import tarfile
import zipfile


class TestAdvancedCommands:
    """
    Тесты продвинутых команд ('grep', 'zip', 'unzip', 'tar', 'untar')
    """

    def test_grep_simple_search(self, shell_instance, test_env):
        """
        Тестирует простой поиск grep в файле.
        """
        output = shell_instance.execute_command("grep", ["PATTERN", "grep_sample.txt"])

        assert "Second line with a PATTERN" in output
        assert "Third line" not in output

    def test_grep_ignore_case(self, shell_instance, test_env):
        """
        Тестирует поиск grep с флагом -i.
        """
        output = shell_instance.execute_command(
            "grep", ["-i", "pattern", "grep_sample.txt"]
        )

        assert "Second line with a PATTERN" in output
        assert "Third line with a different pattern" in output

    def test_grep_recursive(self, shell_instance, test_env):
        """
        Тестирует рекурсивный поиск grep.
        """
        output = shell_instance.execute_command("grep", ["-r", "Hello", "."])

        assert "dir_with_files/file1.txt:1:Hello World" in output.replace("\\", "/")

    def test_grep_directory_error(self, shell_instance, test_env):
        """
        Тестирует ошибку grep при поиске в каталоге без -r.
        """
        output = shell_instance.execute_command("grep", ["Hello", "dir_with_files"])

        assert "является каталогом" in output.lower()
        assert "используйте '-r'" in output.lower()

    def test_zip_unzip(self, shell_instance, test_env):
        """
        Тестирует создание и распаковку ZIP-архива.
        """
        source_dir = "dir_with_files"
        archive_name = "test_archive.zip"
        extract_dir = "extract_zip_here"
        (test_env / extract_dir).mkdir()

        output_zip = shell_instance.execute_command("zip", [source_dir, archive_name])
        archive_path = test_env / archive_name

        assert "успешно заархивирован" in output_zip.lower()
        assert archive_path.exists()

        with zipfile.ZipFile(archive_path, "r") as zip_f:
            assert "dir_with_files/file1.txt" in zip_f.namelist()

        output_unzip = shell_instance.execute_command(
            "unzip", [archive_name, "-d", extract_dir]
        )
        assert "успешно распакован" in output_unzip.lower()

        extracted_file = test_env / extract_dir / source_dir / "file1.txt"

        assert extracted_file.exists()
        assert extracted_file.read_text(encoding="utf-8") == "Hello World"

    def test_tar_untar(self, shell_instance, test_env):
        """
        Тестирует создание и распаковку TAR.GZ-архива.
        """
        source_dir = "dir_with_files"
        archive_name = "test_archive.tar.gz"
        extract_dir = "extract_tar_here"
        (test_env / extract_dir).mkdir()

        output_tar = shell_instance.execute_command("tar", [source_dir, archive_name])
        archive_path = test_env / archive_name

        assert "успешно заархивирован" in output_tar.lower()
        assert archive_path.exists()

        with tarfile.open(archive_path, "r:gz") as tar_f:
            assert "dir_with_files/file1.txt" in tar_f.getnames()

        output_untar = shell_instance.execute_command(
            "untar", [archive_name, "-d", extract_dir]
        )
        assert "успешно распакован" in output_untar.lower()

        extracted_file = test_env / extract_dir / source_dir / "file1.txt"

        assert extracted_file.exists()
        assert extracted_file.read_text(encoding="utf-8") == "Hello World"

import os
import shutil
from pathlib import Path

import pytest

from src.config import HISTORY_FILE, TRASH_DIR, UNDO_FILE
from src.shell import Shell


@pytest.fixture(scope="session")
def shell_instance():
    """
    Создает один экземпляр командной оболочки, который будет использоваться во всех тестах.
    """
    if TRASH_DIR.exists():
        shutil.rmtree(TRASH_DIR)
    TRASH_DIR.mkdir()

    return Shell()


@pytest.fixture
def test_env(tmp_path):
    """
    Создает временную директорию с файлами для каждого теста.
    Также очищает служебные файлы .undo и .history.
    """
    UNDO_FILE.write_text("", encoding="utf-8")
    HISTORY_FILE.write_text("", encoding="utf-8")

    if TRASH_DIR.exists():
        shutil.rmtree(TRASH_DIR)
    TRASH_DIR.mkdir()

    original_dir = Path.cwd()
    os.chdir(tmp_path)

    (tmp_path / "dir_with_files").mkdir()
    (tmp_path / "dir_with_files" / "file1.txt").write_text(
        "Hello World", encoding="utf-8"
    )
    (tmp_path / "dir_with_files" / "file2.log").write_text(
        "Some log data", encoding="utf-8"
    )

    (tmp_path / "empty_dir").mkdir()
    (tmp_path / "top_level_file.txt").write_text("Top level content", encoding="utf-8")

    (tmp_path / "grep_sample.txt").write_text(
        "First line with text.\n"
        "Second line with a PATTERN.\n"
        "Third line with a different pattern.\n",
        encoding="utf-8",
    )

    yield tmp_path

    os.chdir(original_dir)

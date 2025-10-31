from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

TRASH_DIR = BASE_DIR / ".trash"
HISTORY_FILE = BASE_DIR / ".history"
UNDO_FILE = BASE_DIR / ".undo"

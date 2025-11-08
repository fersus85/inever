# main.py
from pathlib import Path
from db import Database
from ui import NeverGameUI


def main():
    # Путь к базе и начальному JSON
    db_path = Path("never_game.db")

    # Инициализация базы
    db = Database(str(db_path))
    db.init_db()

    # Запуск GUI
    NeverGameUI(db)


if __name__ == "__main__":
    main()

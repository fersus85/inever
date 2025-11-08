import sqlite3
import json
import pathlib
import os
from typing import Optional


class Database:
    """Класс для работы с базой данных."""
    def __init__(self, db_path: str = "never_game.db"):
        self.db_path = db_path
        self.seed_file = pathlib.Path(__file__).resolve().parent / "data/seed_data.json"
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    # --- Инициализация ------------------------------------------------------
    def _create_tables(self):
        cur = self.conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            shown INTEGER DEFAULT 0,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
        """)

        self.conn.commit()

    def init_db(self, seed_file: str | None = None):
        """Если база пуста — заполняем начальными вопросами."""
        if seed_file is None:
            seed_file = self.seed_file

        cur = self.conn.cursor()

        cur.execute("SELECT COUNT(*) FROM questions;")
        count = cur.fetchone()[0]
        if count > 0:
            return

        if not os.path.exists(seed_file):
            raise FileNotFoundError(f"Файл с начальными данными не найден: {seed_file}")

        with open(seed_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        for category_name, questions in data.items():
            cur.execute(
                "INSERT OR IGNORE INTO categories (name) VALUES (?);", (category_name,)
            )
            cur.execute("SELECT id FROM categories WHERE name = ?;", (category_name,))
            category_id = cur.fetchone()["id"]

            for q in questions:
                cur.execute(
                    "INSERT INTO questions (text, category_id, shown) VALUES (?, ?, 0);",
                    (q, category_id),
                )

        self.conn.commit()

    # --- Получение данных ----------------------------------------------------
    def get_categories(self) -> list[str]:
        cur = self.conn.cursor()
        cur.execute("SELECT name FROM categories ORDER BY name;")
        return [row["name"] for row in cur.fetchall()]

    def get_random_question(self, category_name: str) -> Optional[dict]:
        """Возвращает случайный вопрос из категории"""
        cur = self.conn.cursor()
        cur.execute(
            """
        SELECT q.id, q.text
        FROM questions q
        JOIN categories c ON q.category_id = c.id
        WHERE c.name = ? AND q.shown = 0
        ORDER BY RANDOM()
        LIMIT 1;
        """,
            (category_name,),
        )
        row = cur.fetchone()
        return dict(row) if row else None

    # --- Изменение данных ----------------------------------------------------
    def mark_shown(self, question_id: int):
        cur = self.conn.cursor()
        cur.execute("UPDATE questions SET shown = 1 WHERE id = ?;", (question_id,))
        self.conn.commit()

    def add_question(self, category_name: str, text: str):
        cur = self.conn.cursor()
        # Проверим наличие категории
        cur.execute("SELECT id FROM categories WHERE name = ?;", (category_name,))
        row = cur.fetchone()
        if not row:
            cur.execute("INSERT INTO categories (name) VALUES (?);", (category_name,))
            category_id = cur.lastrowid
        else:
            category_id = row["id"]

        cur.execute(
            "INSERT INTO questions (text, category_id, shown) VALUES (?, ?, 0);",
            (text.strip(), category_id),
        )
        self.conn.commit()

    def reset_all(self):
        """Сбросить все вопросы (пометить как не показанные)."""
        cur = self.conn.cursor()
        cur.execute("UPDATE questions SET shown = 0;")
        self.conn.commit()

    # --- Завершение ---------------------------------------------------------
    def close(self):
        self.conn.close()


# Пример ручного теста (можно удалить позже)
if __name__ == "__main__":
    db = Database()
    db.init_db()

    print("Категории:", db.get_categories())

    q = db.get_random_question("общие")
    if q:
        print("Случайный вопрос:", q["text"])
        db.mark_shown(q["id"])
    else:
        print("В этой категории вопросы закончились.")

    db.close()

import tkinter as tk
from tkinter import ttk, messagebox
import pathlib
from db import Database


class NeverGameUI:
    def __init__(self, db: Database):
        self.db = db
        self.root = tk.Tk()
        self.root.title("Я никогда не...")
        self.root.geometry("600x400")
        self.root.configure(bg="#1e1e1e")  # тёмная тема
        self.image_path = pathlib.Path(__file__).resolve().parent / "data/pumpkin.png"

        # Основные виджеты
        self.question_label = None
        self.category_buttons = []
        self.create_main_window()

    # --- Основное окно --------------------------------------------------------
    def create_main_window(self):
        # Заголовок
        title = tk.Label(
            self.root,
            text="Сделай свой выбор",
            font=("Segoe UI", 30, "bold"),
            fg="#ffffff",
            bg="#1e1e1e"
        )
        title.pack(pady=10)

        # Текст вопроса
        self.question_label = tk.Label(
            self.root,
            text="Выберите категорию, чтобы начать",
            wraplength=900,
            justify="center",
            font=("Segoe UI", 50),
            fg="#dddddd",
            bg="#1e1e1e"
        )
        self.question_label.pack(pady=40)

        # Кнопки категорий
        categories = self.db.get_categories()
        frame = tk.Frame(self.root, bg="#1e1e1e")
        frame.pack(pady=10)

        for cat in categories:
            btn = tk.Button(
                frame,
                text=cat.capitalize(),
                command=lambda c=cat: self.show_question(c),
                bg="#333333",
                fg="#ffffff",
                activebackground="#444444",
                activeforeground="#ffffff",
                relief="flat",
                font=("Segoe UI", 14),
                padx=10,
                pady=5,
                width=15,
                highlightbackground="orange",  # рамка оранжевая
                highlightthickness=2
            )
            btn.pack(side="left", padx=5, pady=5)
            self.category_buttons.append(btn)

        # Кнопки управления
        bottom = tk.Frame(self.root, bg="#1e1e1e")
        bottom.pack(pady=20)

        add_btn = tk.Button(
            bottom,
            text="Добавить вопрос",
            command=self.add_question_window,
            bg="#444444",
            fg="#ffffff",
            relief="flat",
            font=("Segoe UI", 14),
            padx=10,
            pady=5,
            highlightbackground="orange",
            highlightthickness=2
        )
        add_btn.pack(side="left", padx=5)

        reset_btn = tk.Button(
            bottom,
            text="🔄 Начать заново",
            command=self.reset_questions,
            bg="#444444",
            fg="#ffffff",
            relief="flat",
            font=("Segoe UI", 14),
            padx=10,
            pady=5,
            highlightbackground="orange",
            highlightthickness=2
        )
        reset_btn.pack(side="left", padx=5)
        self.img = tk.PhotoImage(file=self.image_path)
        label_img = tk.Label(self.root, image=self.img, bg="#1e1e1e")
        label_img.pack(side="bottom", pady=10)

        self.root.mainloop()

    # --- Показ вопроса --------------------------------------------------------
    def show_question(self, category_name: str):
        question = self.db.get_random_question(category_name)
        if not question:
            self.question_label.config(
                text=f"В категории «{category_name}» вопросы закончились 😅"
            )
            return

        self.question_label.config(text=question["text"])
        self.db.mark_shown(question["id"])

    # --- Добавление вопроса ---------------------------------------------------
    def add_question_window(self):
        win = tk.Toplevel(self.root)
        win.title("Добавить вопрос")
        win.geometry("400x250")
        win.configure(bg="#1e1e1e")

        tk.Label(
            win, text="Категория:", fg="#ffffff", bg="#1e1e1e", font=("Segoe UI", 10)
        ).pack(pady=(20, 5))

        categories = self.db.get_categories()
        category_var = tk.StringVar(value=categories[0] if categories else "")

        cat_combo = ttk.Combobox(
            win, textvariable=category_var, values=categories, state="readonly"
        )
        cat_combo.pack(pady=5)

        tk.Label(
            win, text="Текст вопроса:", fg="#ffffff", bg="#1e1e1e", font=("Segoe UI", 10)
        ).pack(pady=(10, 5))

        text_box = tk.Text(win, height=4, width=40, wrap="word", font=("Segoe UI", 10))
        text_box.pack(pady=5)

        def save_question():
            category = category_var.get().strip()
            text = text_box.get("1.0", tk.END).strip()
            if not category or not text:
                messagebox.showwarning("Ошибка", "Введите категорию и текст вопроса.")
                return

            self.db.add_question(category, text)
            messagebox.showinfo("Готово", "Вопрос добавлен!")
            win.destroy()

        save_btn = tk.Button(
            win,
            text="Сохранить",
            command=save_question,
            bg="#444444",
            fg="#ffffff",
            relief="flat",
            padx=10,
            pady=5
        )
        save_btn.pack(pady=10)

    # --- Сброс ---------------------------------------------------------------
    def reset_questions(self):
        confirm = messagebox.askyesno("Подтверждение", "Сбросить все вопросы?")
        if not confirm:
            return

        self.db.reset_all()
        self.question_label.config(text="Вопросы сброшены. Можно начинать заново 🎲")
        messagebox.showinfo("Сброс выполнен", "Все вопросы снова доступны.")


# --- Тестовый запуск ----------------------------------------------------------
if __name__ == "__main__":
    db = Database()
    db.init_db()
    NeverGameUI(db)

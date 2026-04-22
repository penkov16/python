"""
GitHub User Finder
Приложение для поиска пользователей GitHub с возможностью сохранения избранных
Автор: Иван Иванов
"""

import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime


class GitHubUserFinder:
    """Основной класс приложения для поиска пользователей GitHub"""

    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("900x650")
        self.root.resizable(True, True)

        # Файл для сохранения избранных пользователей
        self.favorites_file = "favorites.json"

        # Загрузка избранных пользователей
        self.favorites = self.load_favorites()

        # Словарь для хранения данных о пользователях в результатах поиска
        self.current_users = {}

        # Создание интерфейса
        self.setup_ui()

        # Обновление отображения избранного
        self.update_favorites_display()

    def setup_ui(self):
        """Создание пользовательского интерфейса"""

        # Основная рамка
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(
            main_frame,
            text="GitHub User Finder",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=10)

        # Поле поиска
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=10)

        ttk.Label(search_frame, text="Поиск пользователя:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        self.search_entry = ttk.Entry(search_frame, width=40, font=("Arial", 10))
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.search_entry.bind("<Return>", lambda event: self.search_users())

        self.search_button = ttk.Button(
            search_frame,
            text="🔍 Найти",
            command=self.search_users
        )
        self.search_button.pack(side=tk.LEFT, padx=5)

        # Создание вкладок
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)

        # Вкладка результатов поиска
        self.results_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.results_frame, text="📋 Результаты поиска")
        self.create_results_table()

        # Вкладка избранных пользователей
        self.favorites_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.favorites_frame, text="⭐ Избранное")
        self.create_favorites_table()

        # Статус бар
        self.status_bar = ttk.Label(
            main_frame,
            text="✅ Готов к работе. Введите имя пользователя для поиска.",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(fill=tk.X, pady=5)

    def create_results_table(self):
        """Создание таблицы для результатов поиска с кнопками"""

        # Создание фрейма с прокруткой
        container = ttk.Frame(self.results_frame)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Вертикальная прокрутка
        vsb = ttk.Scrollbar(container, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Горизонтальная прокрутка
        hsb = ttk.Scrollbar(container, orient="horizontal")
        hsb.pack(side=tk.BOTTOM, fill=tk.X)

        # Таблица
        self.results_tree = ttk.Treeview(
            container,
            columns=("username", "user_type", "repos", "followers", "action"),
            show="headings",
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=15
        )

        vsb.config(command=self.results_tree.yview)
        hsb.config(command=self.results_tree.xview)

        # Настройка колонок
        self.results_tree.heading("username", text="👤 Имя пользователя")
        self.results_tree.heading("user_type", text="📌 Тип")
        self.results_tree.heading("repos", text="📚 Репозитории")
        self.results_tree.heading("followers", text="👥 Подписчики")
        self.results_tree.heading("action", text="⭐ Действие")

        self.results_tree.column("username", width=200)
        self.results_tree.column("user_type", width=100, anchor="center")
        self.results_tree.column("repos", width=100, anchor="center")
        self.results_tree.column("followers", width=100, anchor="center")
        self.results_tree.column("action", width=120, anchor="center")

        self.results_tree.pack(fill=tk.BOTH, expand=True)

        # Привязка двойного клика для добавления в избранное
        self.results_tree.bind("<Double-Button-1>", self.on_result_double_click)

    def create_favorites_table(self):
        """Создание таблицы для избранных пользователей"""

        # Создание фрейма с прокруткой
        container = ttk.Frame(self.favorites_frame)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Вертикальная прокрутка
        vsb = ttk.Scrollbar(container, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Горизонтальная прокрутка
        hsb = ttk.Scrollbar(container, orient="horizontal")
        hsb.pack(side=tk.BOTTOM, fill=tk.X)

        # Таблица
        self.favorites_tree = ttk.Treeview(
            container,
            columns=("username", "user_type", "repos", "followers", "added_date", "action"),
            show="headings",
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=15
        )

        vsb.config(command=self.favorites_tree.yview)
        hsb.config(command=self.favorites_tree.xview)

        # Настройка колонок
        self.favorites_tree.heading("username", text="👤 Имя пользователя")
        self.favorites_tree.heading("user_type", text="📌 Тип")
        self.favorites_tree.heading("repos", text="📚 Репозитории")
        self.favorites_tree.heading("followers", text="👥 Подписчики")
        self.favorites_tree.heading("added_date", text="📅 Дата добавления")
        self.favorites_tree.heading("action", text="❌ Действие")

        self.favorites_tree.column("username", width=180)
        self.favorites_tree.column("user_type", width=80, anchor="center")
        self.favorites_tree.column("repos", width=90, anchor="center")
        self.favorites_tree.column("followers", width=90, anchor="center")
        self.favorites_tree.column("added_date", width=140, anchor="center")
        self.favorites_tree.column("action", width=80, anchor="center")

        self.favorites_tree.pack(fill=tk.BOTH, expand=True)

        # Привязка двойного клика для удаления
        self.favorites_tree.bind("<Double-Button-1>", self.on_favorite_double_click)

        # Кнопка очистки
        button_frame = ttk.Frame(self.favorites_frame)
        button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(
            button_frame,
            text="🗑️ Очистить всё избранное",
            command=self.clear_all_favorites
        ).pack(side=tk.RIGHT, padx=5)

    def on_result_double_click(self, event):
        """Обработчик двойного клика по результатам поиска"""
        selection = self.results_tree.selection()
        if selection:
            item = selection[0]
            values = self.results_tree.item(item, "values")
            if values and len(values) > 0:
                username = values[0]
                self.add_to_favorites(username)

    def on_favorite_double_click(self, event):
        """Обработчик двойного клика по избранному (удаление)"""
        selection = self.favorites_tree.selection()
        if selection:
            item = selection[0]
            values = self.favorites_tree.item(item, "values")
            if values and len(values) > 0:
                username = values[0]
                self.remove_from_favorites(username)

    def search_users(self):
        """Поиск пользователей на GitHub"""
        username = self.search_entry.get().strip()

        # Проверка: поле поиска не должно быть пустым
        if not username:
            messagebox.showwarning(
                "Ошибка ввода",
                "Поле поиска не может быть пустым!\nПожалуйста, введите имя пользователя GitHub."
            )
            self.status_bar.config(text="❌ Ошибка: поле поиска пустое")
            return

        self.status_bar.config(text=f"🔍 Поиск пользователя '{username}'...")
        self.search_button.config(state="disabled")

        try:
            url = f"https://api.github.com/search/users?q={username}&per_page=20"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                users = data.get("items", [])

                if users:
                    self.display_search_results(users)
                    self.status_bar.config(
                        text=f"✅ Найдено пользователей: {len(users)} | Запрос: '{username}'"
                    )
                else:
                    messagebox.showinfo(
                        "Результаты поиска",
                        f"Пользователи по запросу '{username}' не найдены."
                    )
                    self.status_bar.config(text="❌ Пользователи не найдены")
                    # Очистка таблицы результатов
                    for item in self.results_tree.get_children():
                        self.results_tree.delete(item)
            else:
                messagebox.showerror(
                    "Ошибка API",
                    f"Ошибка при запросе к GitHub API.\nКод ошибки: {response.status_code}"
                )
                self.status_bar.config(text="❌ Ошибка при запросе к API")

        except requests.exceptions.Timeout:
            messagebox.showerror("Ошибка", "Превышено время ожидания ответа от сервера")
            self.status_bar.config(text="❌ Ошибка: таймаут соединения")
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "Ошибка подключения к интернету")
            self.status_bar.config(text="❌ Ошибка: нет подключения к интернету")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
            self.status_bar.config(text=f"❌ Ошибка: {str(e)}")
        finally:
            self.search_button.config(state="normal")

    def display_search_results(self, users):
        """Отображение результатов поиска в таблице"""
        # Очистка текущих результатов
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        self.current_users.clear()

        # Добавление новых результатов
        for user in users:
            username = user["login"]
            user_type = user["type"]

            # Получение дополнительной информации о пользователе
            try:
                user_url = user["url"]
                user_response = requests.get(user_url, timeout=5)
                if user_response.status_code == 200:
                    user_data = user_response.json()
                    repos_count = user_data.get("public_repos", 0)
                    followers_count = user_data.get("followers", 0)
                    self.current_users[username] = user_data
                else:
                    repos_count = "?"
                    followers_count = "?"
                    self.current_users[username] = user
            except:
                repos_count = "?"
                followers_count = "?"
                self.current_users[username] = user

            # Определяем статус (в избранном или нет)
            is_favorite = username in self.favorites
            action_text = "⭐ Добавить" if not is_favorite else "✓ В избранном"

            # Добавление строки в таблицу
            item_id = self.results_tree.insert(
                "",
                "end",
                values=(
                    username,
                    user_type,
                    repos_count,
                    followers_count,
                    action_text
                ),
                tags=(username,)
            )

        # Настройка цвета для строк
        self.results_tree.tag_configure("favorite", background="#e6f3ff")

        # Подсветка уже избранных пользователей
        for username in self.favorites:
            for item in self.results_tree.get_children():
                if self.results_tree.item(item, "values")[0] == username:
                    self.results_tree.item(item, tags=("favorite",))
                    break

    def add_to_favorites(self, username):
        """Добавление пользователя в избранное"""
        # Проверка, не добавлен ли уже пользователь
        if username in self.favorites:
            messagebox.showinfo("Информация", f"Пользователь '{username}' уже в избранном!")
            return

        try:
            # Получение полной информации о пользователе
            if username in self.current_users:
                user_data = self.current_users[username]
            else:
                url = f"https://api.github.com/users/{username}"
                response = requests.get(url, timeout=5)
                if response.status_code != 200:
                    messagebox.showerror("Ошибка", f"Не удалось получить данные о пользователе '{username}'")
                    return
                user_data = response.json()

            # Сохранение информации о пользователе
            favorite_user = {
                "username": user_data["login"],
                "user_type": user_data["type"],
                "repos_count": user_data.get("public_repos", 0),
                "followers_count": user_data.get("followers", 0),
                "avatar_url": user_data.get("avatar_url", ""),
                "profile_url": user_data.get("html_url", ""),
                "added_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            self.favorites[username] = favorite_user
            self.save_favorites()
            self.update_favorites_display()
            self.update_result_action_buttons(username, True)
            self.status_bar.config(text=f"⭐ Пользователь '{username}' добавлен в избранное")
            messagebox.showinfo("Успех", f"Пользователь '{username}' добавлен в избранное!")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить пользователя: {str(e)}")

    def update_result_action_buttons(self, username, is_favorite):
        """Обновление текста действия в результатах поиска"""
        for item in self.results_tree.get_children():
            values = list(self.results_tree.item(item, "values"))
            if values and values[0] == username:
                values[4] = "✓ В избранном" if is_favorite else "⭐ Добавить"
                self.results_tree.item(item, values=values)
                if is_favorite:
                    self.results_tree.item(item, tags=("favorite",))
                else:
                    self.results_tree.item(item, tags=())
                break

    def update_favorites_display(self):
        """Обновление отображения избранных пользователей"""
        # Очистка таблицы
        for item in self.favorites_tree.get_children():
            self.favorites_tree.delete(item)

        # Добавление пользователей из избранного
        for username, user_data in self.favorites.items():
            self.favorites_tree.insert(
                "",
                "end",
                values=(
                    user_data["username"],
                    user_data["user_type"],
                    user_data["repos_count"],
                    user_data["followers_count"],
                    user_data["added_date"],
                    "❌ Удалить"
                ),
                tags=(username,)
            )

        # Обновление статуса
        count = len(self.favorites)
        self.status_bar.config(text=f"⭐ В избранном {count} пользователь(ей)")

    def remove_from_favorites(self, username):
        """Удаление пользователя из избранного"""
        if messagebox.askyesno("Подтверждение", f"Удалить пользователя '{username}' из избранного?"):
            if username in self.favorites:
                del self.favorites[username]
                self.save_favorites()
                self.update_favorites_display()
                self.update_result_action_buttons(username, False)
                self.status_bar.config(text=f"🗑️ Пользователь '{username}' удален из избранного")

    def clear_all_favorites(self):
        """Очистка всего списка избранных пользователей"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить ВСЕХ пользователей из избранного?"):
            self.favorites.clear()
            self.save_favorites()
            self.update_favorites_display()

            # Обновляем кнопки в результатах поиска
            for item in self.results_tree.get_children():
                values = list(self.results_tree.item(item, "values"))
                if values and values[4] != "⭐ Добавить":
                    username = values[0]
                    self.update_result_action_buttons(username, False)

            self.status_bar.config(text="🗑️ Список избранного очищен")

    def load_favorites(self):
        """Загрузка избранных пользователей из JSON файла"""
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, 'r', encoding='utf-8') as file:
                    return json.load(file)
            except:
                return {}
        return {}

    def save_favorites(self):
        """Сохранение избранных пользователей в JSON файл"""
        try:
            with open(self.favorites_file, 'w', encoding='utf-8') as file:
                json.dump(self.favorites, file, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить избранное: {str(e)}")


def main():
    """Главная функция запуска приложения"""
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()


if __name__ == "__main__":
    main()
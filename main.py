import tkinter as tk
from tkinter import messagebox, ttk
import re
import os
import csv
from datetime import datetime
import time

if not os.path.exists("logs"):
    os.makedirs("logs")

ROLES = {1: "admin", 2: "user"}
USERS = {
    "admin": {"password": "1", "email": "admin@boardgames.com", "role_id": 1, "genre": "Все жанры"},
    "player1": {"password": "1", "email": "player@gmail.com", "role_id": 2, "genre": "Стратегии"}
}
GAMES = [
    {"id": 1, "name": "Монополия", "age": 8, "copies": 3},
    {"id": 2, "name": "Колонизаторы", "age": 10, "copies": 2},
    {"id": 3, "name": "Ужас Аркхэма", "age": 14, "copies": 1}
]

CURRENT_USER = None
FAILED_ATTEMPTS = 0
BLOCK_UNTIL = 0
IS_DARK_THEME = False

def log_action(action, result):
    global CURRENT_USER
    username = CURRENT_USER if CURRENT_USER else "unknown"
    role = ROLES[USERS[username]["role_id"]] if username in USERS else "none"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("logs/app.log", "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] [{username}] [{role}] [{action}] [{result}]\n")

def apply_theme(widget):
    bg = "#2e2e2e" if IS_DARK_THEME else "#f0f0f0"
    fg = "#ffffff" if IS_DARK_THEME else "#000000"
    if isinstance(widget, (tk.Tk, tk.Frame, tk.LabelFrame)):
        widget.configure(bg=bg)
    elif isinstance(widget, (tk.Label, tk.Checkbutton)):
        widget.configure(bg=bg, fg=fg)
    elif isinstance(widget, tk.Button):
        widget.configure(bg="#4a4a4a" if IS_DARK_THEME else "#e1e1e1", fg=fg)
    for child in widget.winfo_children():
        apply_theme(child)

def toggle_theme():
    global IS_DARK_THEME
    IS_DARK_THEME = not IS_DARK_THEME
    show_main_screen()

def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()

def handle_login():
    global FAILED_ATTEMPTS, BLOCK_UNTIL, CURRENT_USER
    if time.time() < BLOCK_UNTIL:
        messagebox.showerror("Ошибка", f"Блокировка! Подождите {int(BLOCK_UNTIL - time.time())} сек.")
        return
    u = login_entry.get().strip()
    p = pass_entry.get().strip()
    if u in USERS and USERS[u]["password"] == p:
        FAILED_ATTEMPTS = 0
        CURRENT_USER = u
        log_action("LOGIN", "SUCCESS")
        show_main_screen()
    else:
        FAILED_ATTEMPTS += 1
        log_action("LOGIN", "FAILED")
        if FAILED_ATTEMPTS >= 3:
            BLOCK_UNTIL = time.time() + 30
            messagebox.showerror("Блокировка", "Доступ заблокирован на 30 секунд.")
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль.")

def handle_registration():
    u = r_user.get().strip()
    p = r_pass.get().strip()
    p2 = r_pass2.get().strip()
    em = r_email.get().strip()
    g = r_genre.get().strip()

    if u in USERS:
        error_lbl.config(text="Логин уже занят!")
        return
    if not all([u, p, p2, em, g]):
        messagebox.showerror("Ошибка", "Заполните все поля!")
        return
    if p != p2:
        messagebox.showerror("Ошибка", "Пароли не совпадают!")
        return
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", em):
        messagebox.showerror("Ошибка", "Неверный формат Email!")
        return
    if "admin" in em.split("@")[-1].lower():
        messagebox.showerror("Ошибка", "Домены со словом admin запрещены!")
        return

    USERS[u] = {"password": p, "email": em, "role_id": 2, "genre": g}
    messagebox.showinfo("Успех", "Вы зарегистрированы!")
    show_login_screen()

def delete_game():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Внимание", "Выберите игру!")
        return
    g_id = tree.item(selected)["values"][0]
    if messagebox.askyesno("Удаление", f"Вы действительно хотите удалить запись №{g_id}? Это действие нельзя отменить, и все ваши котики умрут от грусти."):
        global GAMES
        GAMES = [g for g in GAMES if g["id"] != g_id]
        log_action(f"DELETE_GAME_{g_id}", "SUCCESS")
        refresh_table()

def refresh_table():
    for item in tree.get_children():
        tree.delete(item)
    for g in GAMES:
        tree.insert("", "end", values=(g["id"], g["name"], g["age"], g["copies"]))

def export_csv():
    try:
        with open("club_games_export.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["ID", "Название", "Возраст", "Коробки"])
            for g in GAMES:
                w.writerow([g["id"], g["name"], g["age"], g["copies"]])
        log_action("EXPORT_CSV", "SUCCESS")
        messagebox.showinfo("Успех", "Данные выгружены в club_games_export.csv")
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))

def show_login_screen():
    global login_entry, pass_entry
    clear_screen()
    f = tk.Frame(root, padx=20, pady=20)
    f.pack(expand=True)
    tk.Label(f, text="Вход в Клуб", font=("Arial", 16, "bold")).pack(pady=10)
    tk.Label(f, text="Логин:").pack(anchor="w")
    login_entry = tk.Entry(f, width=30)
    login_entry.pack(pady=5)
    tk.Label(f, text="Пароль:").pack(anchor="w")
    pass_entry = tk.Entry(f, show="*", width=30)
    pass_entry.pack(pady=5)
    tk.Button(f, text="Войти", command=handle_login, width=15).pack(pady=10)
    tk.Button(f, text="Регистрация", command=show_register_screen, fg="green").pack()
    apply_theme(root)

def show_register_screen():
    global r_user, r_pass, r_pass2, r_email, r_genre, error_lbl
    clear_screen()
    f = tk.Frame(root, padx=20, pady=20)
    f.pack(expand=True)
    tk.Label(f, text="Регистрация", font=("Arial", 16, "bold")).pack(pady=5)
    
    tk.Label(f, text="Логин:").pack(anchor="w")
    r_user = tk.Entry(f, width=30); r_user.pack()
    tk.Label(f, text="Пароль:").pack(anchor="w")
    r_pass = tk.Entry(f, width=30, show="*"); r_pass.pack()
    tk.Label(f, text="Повтор пароля:").pack(anchor="w")
    r_pass2 = tk.Entry(f, width=30, show="*"); r_pass2.pack()
    tk.Label(f, text="Email:").pack(anchor="w")
    r_email = tk.Entry(f, width=30); r_email.pack()
    tk.Label(f, text="Любимый жанр игр:").pack(anchor="w")
    r_genre = tk.Entry(f, width=30); r_genre.pack()
    
    error_lbl = tk.Label(f, text="", fg="red")
    error_lbl.pack(pady=5)
    tk.Button(f, text="Создать", command=handle_registration).pack(pady=5)
    tk.Button(f, text="Назад", command=show_login_screen).pack()
    apply_theme(root)

def show_main_screen():
    global tree
    clear_screen()
    role = ROLES[USERS[CURRENT_USER]["role_id"]]
    tf = tk.Frame(root, pady=10, bg="#e1e1e1")
    tf.pack(fill="x")
    tk.Label(tf, text=f"Игрок: {CURRENT_USER} ({role})", font=("Arial", 12, "bold"), bg="#e1e1e1").pack(side="left", padx=10)
    tk.Button(tf, text="Тема", command=toggle_theme).pack(side="right", padx=10)
    tk.Button(tf, text="Выйти", command=show_login_screen, fg="red").pack(side="right", padx=5)

    tk.Label(root, text=f"Всего настолок: {len(GAMES)} | Жанр: {USERS[CURRENT_USER]['genre']}", font=("Arial", 10, "italic")).pack(pady=10)

    mf = tk.LabelFrame(root, text=" Настольные игры ")
    mf.pack(fill="both", expand=True, padx=10, pady=10)

    tree = ttk.Treeview(mf, columns=("ID", "Название", "Возраст", "Коробки"), show="headings")
    tree.heading("ID", text="ID"); tree.heading("Название", text="Название")
    tree.heading("Возраст", text="Возраст"); tree.heading("Коробки", text="Коробки")
    tree.pack(fill="both", expand=True, padx=5, pady=5)
    refresh_table()

    bf = tk.Frame(mf); bf.pack(pady=5)
    if role == "admin":
        tk.Button(bf, text="Добавить", command=add_game).pack(side="left", padx=5)
        tk.Button(bf, text="Удалить", command=delete_game).pack(side="left", padx=5)
    else:
        tk.Label(bf, text="*Режим чтения*", fg="gray").pack()

    tk.Button(mf, text="Экспорт в CSV", command=export_csv).pack(pady=5)
    apply_theme(root)

def add_game():
    win = tk.Toplevel(root); win.title("Добавить игру"); win.geometry("250x200")
    tk.Label(win, text="Название:").pack()
    ne = tk.Entry(win); ne.pack()
    tk.Label(win, text="Возраст:").pack()
    ae = tk.Entry(win); ae.pack()
    tk.Label(win, text="Коробки:").pack()
    ce = tk.Entry(win); ce.pack()
    def save():
        n, a, c = ne.get().strip(), ae.get().strip(), ce.get().strip()
        if not n or not a or not c or len(n) < 3 or not a.isdigit() or not c.isdigit():
            messagebox.showerror("Ошибка", "Проверьте заполнение полей!")
            return
        new_id = max([g["id"] for g in GAMES]) + 1 if GAMES else 1
        GAMES.append({"id": new_id, "name": n, "age": int(a), "copies": int(c)})
        log_action(f"CREATE_GAME_{new_id}", "SUCCESS")
        refresh_table(); win.destroy()
    tk.Button(win, text="Сохранить", command=save).pack(pady=10)
    apply_theme(win)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Клуб настольных игр")
    root.geometry("700x500")
    show_login_screen()
    root.mainloop()

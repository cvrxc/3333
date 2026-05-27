import tkinter as tk
from tkinter import messagebox, ttk
import urllib.request
import json
import os
from datetime import datetime
import webbrowser

FAV_FILE = 'favorites.json'

def load_favorites():
    if os.path.exists(FAV_FILE):
        with open(FAV_FILE, 'r') as f:
            return json.load(f)
    return []

def save_favorites(favorites):
    with open(FAV_FILE, 'w') as f:
        json.dump(favorites, f, indent=4)

def format_date(date_str):
    if date_str:
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%SZ")
            return dt.strftime("%d.%m.%Y")
        except:
            return date_str
    return "Не указано"

def open_url(url):
    webbrowser.open(url)

def display_user_info(user_data, info_scrollable_frame, info_header):
    # Очищаем предыдущую информацию
    for widget in info_scrollable_frame.winfo_children():
        widget.destroy()
    
    if user_data.get('avatar_url'):
        info_header.config(text=f"👤 {user_data.get('login', 'Пользователь')}")
    
    # Создаём карточки с информацией
    info_fields = [
        ("🔑 Логин", user_data.get('login', 'Не указано')),
        ("📛 Имя", user_data.get('name', 'Не указано')),
        ("🏢 Компания", user_data.get('company', 'Не указано')),
        ("🌐 Веб-сайт", user_data.get('blog', 'Не указано')),
        ("📍 Локация", user_data.get('location', 'Не указано')),
        ("📧 Email", user_data.get('email', 'Не указано')),
        ("📝 Био", user_data.get('bio', 'Не указано')),
        ("📅 Дата регистрации", format_date(user_data.get('created_at', ''))),
        ("🔄 Последнее обновление", format_date(user_data.get('updated_at', ''))),
    ]
    
    for label, value in info_fields:
        if value and value != "Не указано":
            frame = tk.Frame(info_scrollable_frame, bg=COLOR_CARD)
            frame.pack(fill=tk.X, pady=5)
            
            tk.Label(frame, text=f"{label}:", font=('Segoe UI', 11, 'bold'),
                    bg=COLOR_CARD, fg=COLOR_ACCENT, width=18, anchor=tk.W).pack(side=tk.LEFT)
            
            if label == "🌐 Веб-сайт" and value != "Не указано" and value.startswith('http'):
                link_label = tk.Label(frame, text=value, font=FONT_INFO,
                                     bg=COLOR_CARD, fg="#58a6ff", cursor="hand2")
                link_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
                link_label.bind("<Button-1>", lambda e, url=value: open_url(url))
            else:
                tk.Label(frame, text=value, font=FONT_INFO,
                        bg=COLOR_CARD, fg=COLOR_FG, wraplength=300, justify=tk.LEFT).pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    # Статистика
    stats_frame = tk.Frame(info_scrollable_frame, bg=COLOR_CARD)
    stats_frame.pack(fill=tk.X, pady=15)
    
    stats = [
        ("📊 Репозитории", user_data.get('public_repos', 0)),
        ("👥 Подписчики", user_data.get('followers', 0)),
        ("👤 Подписки", user_data.get('following', 0)),
        ("⭐ Gists", user_data.get('public_gists', 0)),
    ]
    
    for stat_name, stat_value in stats:
        stat_card = tk.Frame(stats_frame, bg=COLOR_BG, relief=tk.RIDGE, bd=1)
        stat_card.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=3, pady=5)
        
        tk.Label(stat_card, text=stat_name, font=('Segoe UI', 9),
                bg=COLOR_BG, fg=COLOR_FG).pack(pady=(5, 0))
        tk.Label(stat_card, text=str(stat_value), font=('Segoe UI', 18, 'bold'),
                bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=(0, 5))
    
    # Ссылка на GitHub
    if user_data.get('html_url'):
        github_link = tk.Frame(info_scrollable_frame, bg=COLOR_CARD)
        github_link.pack(fill=tk.X, pady=10)
        
        link_btn = tk.Button(github_link, text=f"🔗 Открыть профиль на GitHub",
                            command=lambda: open_url(user_data['html_url']),
                            font=FONT_BTN, bg=COLOR_ACCENT, fg=COLOR_FG,
                            activebackground="#2ea043", cursor="hand2",
                            relief=tk.FLAT, padx=10, pady=5)
        link_btn.pack()

def search_user(entry_search, btn_search, listbox, info_scrollable_frame, info_header):
    username = entry_search.get().strip()
    if not username:
        messagebox.showwarning("Внимание", "Поле поиска не должно быть пустым.")
        return
    
    # Анимация загрузки
    btn_search.config(text="Загрузка...", state=tk.DISABLED)
    btn_search.update()
    
    url = f"https://api.github.com/users/{username}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'GitHubUserFinder/1.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data_bytes = response.read()
            data_str = data_bytes.decode('utf-8')
            data = json.loads(data_str)
            display_results(listbox, [data])
            display_user_info(data, info_scrollable_frame, info_header)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            messagebox.showerror("Не найдено", f"Пользователь '{username}' не найден.")
        else:
            messagebox.showerror("Ошибка", f"Ошибка HTTP: {e.code}")
    except urllib.error.URLError:
        messagebox.showerror("Ошибка", "Проверьте подключение к интернету.")
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))
    finally:
        btn_search.config(text="Поиск", state=tk.NORMAL)

def display_results(listbox, users):
    listbox.delete(0, tk.END)
    for user in users:
        listbox.insert(tk.END, user['login'])

def load_user_details(username, info_scrollable_frame, info_header):
    url = f"https://api.github.com/users/{username}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'GitHubUserFinder/1.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            display_user_info(data, info_scrollable_frame, info_header)
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

def on_user_select(event, listbox, info_scrollable_frame, info_header):
    selection = listbox.curselection()
    if selection:
        username = listbox.get(selection)
        load_user_details(username, info_scrollable_frame, info_header)

def add_to_favorites(listbox, favorites):
    selection = listbox.curselection()
    if not selection:
        messagebox.showinfo("Внимание", "Выберите пользователя из списка.")
        return
    username = listbox.get(selection)
    if username in favorites:
        messagebox.showinfo("Информация", f"Пользователь '{username}' уже в избранных.")
        return
    favorites.append(username)
    save_favorites(favorites)
    messagebox.showinfo("Готово", f"⭐ {username} добавлен в избранное!")

def show_favorites(favorites, root, entry_search, btn_search, listbox, info_scrollable_frame, info_header):
    if not favorites:
        messagebox.showinfo("Избранное", "📭 Нет избранных пользователей.")
    else:
        # Красивое окно с избранными
        fav_window = tk.Toplevel(root)
        fav_window.title("Избранные пользователи")
        fav_window.geometry("400x500")
        fav_window.configure(bg=COLOR_BG)
        fav_window.resizable(False, False)
        
        tk.Label(fav_window, text="⭐ Избранные пользователи", font=FONT_TITLE,
                bg=COLOR_BG, fg=COLOR_ACCENT).pack(pady=20)
        
        fav_listbox = tk.Listbox(fav_window, font=FONT_BIG, bg=COLOR_CARD,
                                 fg=COLOR_FG, selectbackground=COLOR_ACCENT,
                                 relief=tk.FLAT, bd=1)
        fav_listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        for fav in favorites:
            fav_listbox.insert(tk.END, fav)
        
        def open_selected_favorite():
            selection = fav_listbox.curselection()
            if selection:
                username = fav_listbox.get(selection)
                entry_search.delete(0, tk.END)
                entry_search.insert(0, username)
                search_user(entry_search, btn_search, listbox, info_scrollable_frame, info_header)
                fav_window.destroy()
        
        btn_open = tk.Button(fav_window, text="Открыть профиль", command=open_selected_favorite,
                            font=FONT_BTN, bg=COLOR_ACCENT, fg=COLOR_FG,
                            activebackground="#2ea043", relief=tk.FLAT,
                            padx=20, pady=10, cursor="hand2")
        btn_open.pack(pady=10)
        
        btn_close = tk.Button(fav_window, text="Закрыть", command=fav_window.destroy,
                             font=FONT_BTN, bg="#1f6f8b", fg=COLOR_FG,
                             activebackground="#2a8ab0", relief=tk.FLAT,
                             padx=20, pady=10, cursor="hand2")
        btn_close.pack(pady=(0, 20))

# Основное окно
root = tk.Tk()
root.title("GitHub User Finder")
root.geometry("900x700")
root.configure(bg="#0d1117")
root.resizable(True, True)

# Стили
COLOR_BG = "#0d1117"
COLOR_FG = "#ffffff"
COLOR_ACCENT = "#238636"
COLOR_ERROR = "#f85149"
COLOR_CARD = "#161b22"
COLOR_BORDER = "#30363d"

favorites = load_favorites()

# Шрифты
FONT_TITLE = ('Segoe UI', 24, 'bold')
FONT_BIG = ('Segoe UI', 12)
FONT_BTN = ('Segoe UI', 11, 'bold')
FONT_INFO = ('Segoe UI', 11)

# Заголовок
title_label = tk.Label(root, text="🐙 GitHub User Finder", font=FONT_TITLE,
                       bg=COLOR_BG, fg=COLOR_ACCENT)
title_label.pack(pady=20)

# Основной контейнер
main_container = tk.Frame(root, bg=COLOR_BG)
main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

# Левая панель (поиск и результаты)
left_panel = tk.Frame(main_container, bg=COLOR_CARD, relief=tk.FLAT, bd=1)
left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

# Поисковая секция
search_frame = tk.Frame(left_panel, bg=COLOR_CARD)
search_frame.pack(fill=tk.X, padx=15, pady=15)

search_label = tk.Label(search_frame, text="🔍 Введите имя пользователя GitHub:",
                        font=FONT_BIG, bg=COLOR_CARD, fg=COLOR_FG)
search_label.pack(anchor=tk.W, pady=(0, 5))

search_entry_frame = tk.Frame(search_frame, bg=COLOR_CARD)
search_entry_frame.pack(fill=tk.X)

entry_search = tk.Entry(search_entry_frame, font=FONT_BIG, bg=COLOR_BG,
                        fg=COLOR_FG, insertbackground=COLOR_FG,
                        relief=tk.FLAT, bd=1, highlightthickness=1,
                        highlightcolor=COLOR_ACCENT, highlightbackground=COLOR_BORDER)
entry_search.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

btn_search = tk.Button(search_entry_frame, text="Поиск",
                       font=FONT_BTN, bg=COLOR_ACCENT, fg=COLOR_FG,
                       activebackground="#2ea043", activeforeground=COLOR_FG,
                       relief=tk.FLAT, padx=20, pady=5, cursor="hand2")
btn_search.pack(side=tk.RIGHT)

# Результаты поиска
results_label = tk.Label(left_panel, text="📋 Результаты поиска:",
                         font=('Segoe UI', 12, 'bold'), bg=COLOR_CARD, fg=COLOR_FG)
results_label.pack(anchor=tk.W, padx=15, pady=(0, 5))

results_frame = tk.Frame(left_panel, bg=COLOR_CARD)
results_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

scrollbar = tk.Scrollbar(results_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

listbox = tk.Listbox(results_frame, yscrollcommand=scrollbar.set,
                     font=FONT_BIG, bg=COLOR_BG, fg=COLOR_FG,
                     selectbackground=COLOR_ACCENT, selectforeground=COLOR_FG,
                     relief=tk.FLAT, bd=1, highlightthickness=0)
listbox.pack(fill=tk.BOTH, expand=True)
scrollbar.config(command=listbox.yview)

# Правая панель (информация о пользователе)
right_panel = tk.Frame(main_container, bg=COLOR_CARD, relief=tk.FLAT, bd=1)
right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

# Заголовок информации
info_header = tk.Label(right_panel, text="👤 Информация о пользователе",
                       font=('Segoe UI', 14, 'bold'), bg=COLOR_CARD, fg=COLOR_ACCENT)
info_header.pack(pady=15)

# Контейнер для информации с прокруткой
info_canvas = tk.Canvas(right_panel, bg=COLOR_CARD, highlightthickness=0)
info_scrollbar = tk.Scrollbar(right_panel, orient="vertical", command=info_canvas.yview)
info_scrollable_frame = tk.Frame(info_canvas, bg=COLOR_CARD)

info_scrollable_frame.bind(
    "<Configure>",
    lambda e: info_canvas.configure(scrollregion=info_canvas.bbox("all"))
)

info_canvas.create_window((0, 0), window=info_scrollable_frame, anchor="nw")
info_canvas.configure(yscrollcommand=info_scrollbar.set)

info_canvas.pack(side="left", fill="both", expand=True, padx=15, pady=(0, 15))
info_scrollbar.pack(side="right", fill="y")

# Кнопки управления внизу
buttons_frame = tk.Frame(right_panel, bg=COLOR_CARD)
buttons_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=15)

btn_add = tk.Button(buttons_frame, text="⭐ Добавить в избранное",
                    font=FONT_BTN, bg=COLOR_ACCENT, fg=COLOR_FG,
                    activebackground="#2ea043", activeforeground=COLOR_FG,
                    relief=tk.FLAT, padx=10, pady=8, cursor="hand2")
btn_add.pack(side=tk.LEFT, padx=5)

btn_show = tk.Button(buttons_frame, text="📚 Показать избранное",
                     font=FONT_BTN, bg="#1f6f8b", fg=COLOR_FG,
                     activebackground="#2a8ab0", activeforeground=COLOR_FG,
                     relief=tk.FLAT, padx=10, pady=8, cursor="hand2")
btn_show.pack(side=tk.LEFT, padx=5)

# Привязываем команды к кнопкам после создания всех функций
btn_search.config(command=lambda: search_user(entry_search, btn_search, listbox, info_scrollable_frame, info_header))
btn_add.config(command=lambda: add_to_favorites(listbox, favorites))
btn_show.config(command=lambda: show_favorites(favorites, root, entry_search, btn_search, listbox, info_scrollable_frame, info_header))
listbox.bind('<<ListboxSelect>>', lambda event: on_user_select(event, listbox, info_scrollable_frame, info_header))
entry_search.bind('<Return>', lambda event: search_user(entry_search, btn_search, listbox, info_scrollable_frame, info_header))

# Стартовое сообщение
welcome_text = tk.Label(info_scrollable_frame, 
                       text="👋 Добро пожаловать!\n\nВведите имя пользователя GitHub\nв поле слева и нажмите 'Поиск'",
                       font=('Segoe UI', 12), bg=COLOR_CARD, fg=COLOR_FG,
                       justify=tk.CENTER)
welcome_text.pack(expand=True, pady=50)

root.mainloop()

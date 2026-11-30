import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import threading
import os
import time
import json

import blocker

SETTINGS_FILE = "focus_guard_settings.json"

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "theme": "dark", 
        "time_minutes": 60,
        "sites": "youtube.com",
        "procs": "steam.exe"
    }

def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)

class FocusGuardApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.settings = load_settings()
        ctk.set_appearance_mode(self.settings.get("theme", "dark"))
        ctk.set_default_color_theme("green")

        self.title("Focus Guard")
        self.geometry("550x750")
        self.configure(fg_color=("#F4F5F7", "#121212")) 

        self.tasks = []
        self.stop_event = threading.Event()
        self.killer_thread = None
        self.active = False
        self.lock_end_time = 0 
        self.timer_running = False

        self.build_ui()

    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header, text="Focus Guard", font=("Segoe UI", 24, "bold"), 
            text_color=("#1A1A1A", "#FFFFFF")
        ).pack(side="left")
        
        self.settings_btn = ctk.CTkButton(
            header, text="⚙", width=40, height=40, font=("Segoe UI", 20), 
            fg_color=("#E5E7EB", "#2A2A2A"), hover_color=("#D1D5DB", "#3A3A3A"), 
            text_color=("#1A1A1A", "#FFFFFF"),
            corner_radius=10, command=self.open_settings
        )
        self.settings_btn.pack(side="right")

        self.timer_label = ctk.CTkLabel(self, text="", font=("Segoe UI", 48, "bold"), text_color="#FF7B00")
        self.timer_label.pack(pady=(10, 20))

        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=20, pady=5)

        self.task_entry = ctk.CTkEntry(
            input_frame, placeholder_text="Что нужно сделать?", height=45, 
            font=("Segoe UI", 14), fg_color=("#FFFFFF", "#2A2A2A"), 
            border_color=("#D1D5DB", "#3A3A3A"), text_color=("#1A1A1A", "#FFFFFF"),
            corner_radius=10
        )
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        add_btn = ctk.CTkButton(
            input_frame, text="+", width=45, height=45, font=("Segoe UI", 24, "bold"), 
            fg_color="#FF007F", hover_color="#E0006F", corner_radius=10, command=self.add_task
        )
        add_btn.pack(side="right")

        self.tasks_container = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0)
        self.tasks_container.pack(fill="both", expand=True, padx=10, pady=5)

        self.start_btn = ctk.CTkButton(
            self, text="🚀 НАЧАТЬ БЛОКИРОВКУ", height=55, 
            font=("Segoe UI", 16, "bold"), 
            fg_color="#FF5E00", hover_color="#E65500",
            corner_radius=12,
            command=self.toggle_block
        )
        self.start_btn.pack(fill="x", padx=20, pady=(10, 20))

    def open_settings(self):
        settings_win = ctk.CTkToplevel(self)
        settings_win.title("Настройки")
        settings_win.geometry("400x450")
        settings_win.transient(self)
        settings_win.grab_set()
        settings_win.configure(fg_color=("#F4F5F7", "#121212"))

        ctk.CTkLabel(settings_win, text="Настройки", font=("Segoe UI", 20, "bold"), text_color=("#1A1A1A", "#FFFFFF")).pack(pady=20)

        ctk.CTkLabel(settings_win, text="Тема оформления:", font=("Segoe UI", 14), text_color=("#4B5563", "#CCCCCC")).pack(pady=(10, 0))
        theme_var = ctk.StringVar(value=self.settings.get("theme", "dark"))
        
        # ТУТ УБРАЛИ СИСТЕМНУЮ ТЕМУ
        theme_menu = ctk.CTkOptionMenu(settings_win, values=["dark", "light"], variable=theme_var, fg_color=("#E5E7EB", "#2A2A2A"), button_color="#FF007F", text_color=("#1A1A1A", "#FFFFFF"))
        theme_menu.pack(pady=5)

        ctk.CTkLabel(settings_win, text="Время блокировки (мин):", font=("Segoe UI", 14), text_color=("#4B5563", "#CCCCCC")).pack(pady=(15, 0))
        time_entry = ctk.CTkEntry(settings_win, width=100, fg_color=("#FFFFFF", "#2A2A2A"), border_color=("#D1D5DB", "#3A3A3A"), text_color=("#1A1A1A", "#FFFFFF"))
        time_entry.insert(0, str(self.settings.get("time_minutes", 60)))
        time_entry.pack(pady=5)

        ctk.CTkLabel(settings_win, text="Сайты (через запятую):", font=("Segoe UI", 14), text_color=("#4B5563", "#CCCCCC")).pack(pady=(15, 0))
        sites_entry = ctk.CTkEntry(settings_win, width=250, fg_color=("#FFFFFF", "#2A2A2A"), border_color=("#D1D5DB", "#3A3A3A"), text_color=("#1A1A1A", "#FFFFFF"))
        sites_entry.insert(0, self.settings.get("sites", "youtube.com"))
        sites_entry.pack(pady=5)

        ctk.CTkLabel(settings_win, text="Процессы (через запятую):", font=("Segoe UI", 14), text_color=("#4B5563", "#CCCCCC")).pack(pady=(15, 0))
        procs_entry = ctk.CTkEntry(settings_win, width=250, fg_color=("#FFFFFF", "#2A2A2A"), border_color=("#D1D5DB", "#3A3A3A"), text_color=("#1A1A1A", "#FFFFFF"))
        procs_entry.insert(0, self.settings.get("procs", "steam.exe"))
        procs_entry.pack(pady=5)

        def save_and_close():
            try:
                new_time = int(time_entry.get().strip())
                if new_time <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Введи нормальное число минут (целое, больше 0).")
                return

            self.settings["theme"] = theme_var.get()
            self.settings["time_minutes"] = new_time
            self.settings["sites"] = sites_entry.get().strip()
            self.settings["procs"] = procs_entry.get().strip()

            save_settings(self.settings)
            ctk.set_appearance_mode(self.settings["theme"])
            
            self.configure(fg_color=("#F4F5F7", "#121212") if self.settings["theme"] == "light" else "#121212")
            
            messagebox.showinfo("Успех", "Настройки сохранены!")
            settings_win.destroy()

        save_btn = ctk.CTkButton(settings_win, text="Сохранить", fg_color="#FF5E00", hover_color="#E65500", command=save_and_close)
        save_btn.pack(pady=20)

    def add_task(self):
        name = self.task_entry.get().strip()
        if not name:
            return
        self.tasks.append({"name": name, "file": None})
        self.task_entry.delete(0, "end")
        self.render_tasks()

    def render_tasks(self):
        for w in self.tasks_container.winfo_children():
            w.destroy()

        if not self.tasks:
            ctk.CTkLabel(self.tasks_container, text="Нет задач. Добавь первую!", text_color=("#6B7280", "#666666")).pack(pady=20)
            return

        for i, task in enumerate(self.tasks):
            card = ctk.CTkFrame(self.tasks_container, fg_color=("#FFFFFF", "#222222"), corner_radius=12)
            card.pack(fill="x", pady=6, padx=5)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=12)

            ctk.CTkLabel(inner, text=task["name"], font=("Segoe UI", 16, "bold"), text_color=("#1A1A1A", "#FFFFFF")).pack(anchor="w")

            status_text = "СДАНО" if task["file"] else "В РАБОТЕ"
            badge_color = ("#D1FAE5", "#005533") if task["file"] else ("#F3F4F6", "#333333")
            text_color = ("#10B981", "#00FF88") if task["file"] else ("#6B7280", "#AAAAAA")
            
            badge = ctk.CTkLabel(inner, text=status_text, fg_color=badge_color, text_color=text_color, 
                                 corner_radius=6, font=("Segoe UI", 10, "bold"), height=24)
            badge.pack(anchor="w", pady=(5, 10))

            if not task["file"]:
                btn = ctk.CTkButton(
                    inner, text="Загрузить файл", height=32, 
                    fg_color=("#F3F4F6", "#333333"), text_color=("#374151", "#FFFFFF"), 
                    hover_color=("#E5E7EB", "#444444"), corner_radius=8,
                    command=lambda idx=i: self.upload_file(idx)
                )
                btn.pack(anchor="e")
            else:
                ctk.CTkLabel(inner, text=f"📎 {os.path.basename(task['file'])}", text_color=("#6B7280", "#888888"), font=("Segoe UI", 12)).pack(anchor="e")

    def upload_file(self, idx):
        path = filedialog.askopenfilename(title="Выбери файл с готовой работой")
        if path:
            if os.path.getsize(path) == 0:
                messagebox.showwarning("Пустой файл", "Файл пустой. Так не пойдёт.")
                return
            self.tasks[idx]["file"] = path
            self.render_tasks()
            self.check_all_done()

    def check_all_done(self):
        if self.active and self.tasks and all(t["file"] for t in self.tasks):
            self.stop_block(success=True)

    def toggle_block(self):
        if not self.active:
            self.start_block()
        else:
            messagebox.showwarning("Не так быстро", "Ты не можешь просто так снять блокировку! Сдай задачи или дождись конца таймера.")

    def start_block(self):
        if not self.tasks:
            messagebox.showwarning("Нет задач", "Добавь хотя бы одну задачу.")
            return

        sites = [s.strip() for s in self.settings["sites"].split(",") if s.strip()]
        procs = [p.strip() for p in self.settings["procs"].split(",") if p.strip()]

        try:
            if sites:
                blocker.block_sites(sites)
        except PermissionError:
            messagebox.showerror("Нет прав", "Запусти программу от имени администратора.")
            return

        self.stop_event.clear()
        if procs:
            self.killer_thread = blocker.ProcessKiller(procs, self.stop_event)
            self.killer_thread.start()

        self.active = True
        self.lock_end_time = time.time() + (self.settings["time_minutes"] * 60)
        self.timer_running = True
        
        self.start_btn.configure(text="⛔ БЛОКИРОВКА АКТИВНА", fg_color=("#D1D5DB", "#333333"), hover_color=("#D1D5DB", "#333333"), text_color=("#6B7280", "#888888"))
        self.update_timer()

    def stop_block(self, success=False, time_out=False):
        self.stop_event.set()
        blocker.unblock_sites()
        self.active = False
        self.timer_running = False
        
        self.start_btn.configure(text="🚀 НАЧАТЬ БЛОКИРОВКУ", fg_color="#FF5E00", hover_color="#E65500", text_color="#FFFFFF")
        self.timer_label.configure(text="")

        if success:
            messagebox.showinfo("Молодец!", "Все задачи сданы. Блокировка снята. Отдыхай!")
        elif time_out:
            messagebox.showinfo("Время вышло", "Таймер блокировки закончился. Блокировка снята.")

    def update_timer(self):
        if not self.timer_running:
            return

        remaining = int(self.lock_end_time - time.time())
        if remaining > 0:
            mins, secs = divmod(remaining, 60)
            self.timer_label.configure(text=f"{mins:02d}:{secs:02d}")
            self.after(1000, self.update_timer)
        else:
            self.stop_block(time_out=True)

    def on_close(self):
        if self.active:
            messagebox.showwarning("Доступ запрещен", "Программа заблокирована. Сдай задачи или дождись окончания таймера!")
        else:
            self.destroy()

if __name__ == "__main__":
    blocker.request_admin()
    app = FocusGuardApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
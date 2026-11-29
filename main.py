import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import threading
import os
import time

import blocker

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

class FocusGuardApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Focus Guard")
        self.geometry("550x750")
        self.configure(fg_color="#F4F5F7")

        self.tasks = []
        self.stop_event = threading.Event()
        self.killer_thread = None
        self.active = False
        
        # --- НАСТРОЙКИ ---
        self.LOCK_DURATION_MINUTES = 180 # Таймер на 45 минут
        self.lock_end_time = 0 
        self.timer_running = False

        self.build_ui()

    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(header, text="Focus Guard", font=("Segoe UI", 24, "bold"), text_color="#1A1A1A").pack(side="left")
        
        status_text = "Активен" if self.active else "Отдых"
        status_color = "#10B981" if self.active else "#9CA3AF"
        self.status_dot = ctk.CTkLabel(header, text=f"● {status_text}", font=("Segoe UI", 14), text_color=status_color)
        self.status_dot.pack(side="right")

        self.timer_label = ctk.CTkLabel(self, text="", font=("Segoe UI", 32, "bold"), text_color="#EF4444")
        self.timer_label.pack(pady=(0, 10))

        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=20, pady=5)

        self.task_entry = ctk.CTkEntry(input_frame, placeholder_text="Что нужно сделать?", height=40, font=("Segoe UI", 14))
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        add_btn = ctk.CTkButton(input_frame, text="+", width=40, height=40, font=("Segoe UI", 20), command=self.add_task)
        add_btn.pack(side="right")

        settings_frame = ctk.CTkFrame(self, fg_color="transparent")
        settings_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(settings_frame, text="Сайты:", font=("Segoe UI", 12), text_color="#6B7280").grid(row=0, column=0, sticky="w")
        self.sites_entry = ctk.CTkEntry(settings_frame, height=35)
        self.sites_entry.insert(0, "youtube.com")
        self.sites_entry.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=2)
        
        ctk.CTkLabel(settings_frame, text="Процессы:", font=("Segoe UI", 12), text_color="#6B7280").grid(row=1, column=0, sticky="w")
        self.procs_entry = ctk.CTkEntry(settings_frame, height=35)
        self.procs_entry.insert(0, "steam.exe")
        self.procs_entry.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=2)
        
        settings_frame.grid_columnconfigure(1, weight=1)

        self.tasks_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.tasks_container.pack(fill="both", expand=True, padx=10, pady=5)

        self.start_btn = ctk.CTkButton(
            self, text="🚀 Начать блокировку", height=50, 
            font=("Segoe UI", 16, "bold"), 
            fg_color="#EF4444", hover_color="#DC2626",
            command=self.toggle_block
        )
        self.start_btn.pack(fill="x", padx=20, pady=(10, 20))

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
            ctk.CTkLabel(self.tasks_container, text="Нет задач. Добавь первую!", text_color="#9CA3AF").pack(pady=20)
            return

        for i, task in enumerate(self.tasks):
            card = ctk.CTkFrame(self.tasks_container, fg_color="#FFFFFF", corner_radius=12)
            card.pack(fill="x", pady=6, padx=5)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=12)

            ctk.CTkLabel(inner, text=task["name"], font=("Segoe UI", 16, "bold"), text_color="#1A1A1A").pack(anchor="w")

            status_text = "Сдано" if task["file"] else "В работе"
            badge_color = "#D1FAE5" if task["file"] else "#F3F4F6"
            text_color = "#10B981" if task["file"] else "#6B7280"
            
            badge = ctk.CTkLabel(inner, text=status_text, fg_color=badge_color, text_color=text_color, 
                                 corner_radius=6, font=("Segoe UI", 11), height=24)
            badge.pack(anchor="w", pady=(5, 5))

            if not task["file"]:
                btn = ctk.CTkButton(inner, text="Загрузить файл", height=32, fg_color="#F3F4F6", text_color="#374151", hover_color="#E5E7EB",
                                    command=lambda idx=i: self.upload_file(idx))
                btn.pack(anchor="e")
            else:
                ctk.CTkLabel(inner, text=f"📎 {os.path.basename(task['file'])}", text_color="#6B7280", font=("Segoe UI", 12)).pack(anchor="e")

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
            # Теперь кнопка тоже не даёт просто так снять блокировку
            messagebox.showwarning("Не так быстро", "Ты не можешь просто так снять блокировку! Сдай задачи или дождись конца таймера.")

    def start_block(self):
        if not self.tasks:
            messagebox.showwarning("Нет задач", "Добавь хотя бы одну задачу.")
            return

        sites = [s.strip() for s in self.sites_entry.get().split(",") if s.strip()]
        procs = [p.strip() for p in self.procs_entry.get().split(",") if p.strip()]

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
        self.lock_end_time = time.time() + (self.LOCK_DURATION_MINUTES * 60)
        self.timer_running = True
        
        # Меняем кнопку, но она теперь просто ругается
        self.start_btn.configure(text="⛔ Снять блокировку", fg_color="#6B7280", hover_color="#4B5563")
        self.status_dot.configure(text="● Активен", text_color="#EF4444")
        self.update_timer()

    def stop_block(self, success=False, time_out=False):
        self.stop_event.set()
        blocker.unblock_sites()
        self.active = False
        self.timer_running = False
        
        self.start_btn.configure(text="🚀 Начать блокировку", fg_color="#EF4444", hover_color="#DC2626")
        self.status_dot.configure(text="● Отдых", text_color="#10B981")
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
            self.timer_label.configure(text=f"⏳ {mins:02d}:{secs:02d}")
            self.after(1000, self.update_timer)
        else:
            self.stop_block(time_out=True)

    def on_close(self):
        if self.active:
            # Если блокировка активна — просто игнорируем попытку закрытия и ругаемся
            messagebox.showwarning("Доступ запрещен", "Программа заблокирована. Сдай задачи или дождись окончания таймера!")
        else:
            # Если блокировка неактивна — закрываемся спокойно
            self.destroy()

if __name__ == "__main__":
    blocker.request_admin()
    app = FocusGuardApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
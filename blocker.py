import os
import shutil
import subprocess
import ctypes
import sys
import time
import threading

HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"
BACKUP_PATH = r"C:\Windows\System32\drivers\etc\hosts.focusguard.bak"

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def request_admin():
    """Перезапускает скрипт с правами администратора."""
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
        sys.exit()

def backup_hosts():
    if not os.path.exists(BACKUP_PATH):
        shutil.copy2(HOSTS_PATH, BACKUP_PATH)

def restore_hosts():
    if os.path.exists(BACKUP_PATH):
        shutil.copy2(BACKUP_PATH, HOSTS_PATH)
        os.remove(BACKUP_PATH)

def block_sites(domains):
    """Добавляет домены в hosts, блокируя их."""
    backup_hosts()
    with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    marker_start = "# === FOCUS GUARD START ==="
    marker_end = "# === FOCUS GUARD END ==="

    if marker_start in content:
        before = content.split(marker_start)[0]
        after = content.split(marker_end)[-1]
        content = before + after

    block_lines = [marker_start]
    for d in domains:
        block_lines.append(f"127.0.0.1 {d}")
        block_lines.append(f"127.0.0.1 www.{d}")
    block_lines.append(marker_end)

    with open(HOSTS_PATH, "w", encoding="utf-8") as f:
        f.write(content.rstrip() + "\n\n" + "\n".join(block_lines) + "\n")

    subprocess.run(["ipconfig", "/flushdns"], capture_output=True)

def unblock_sites():
    """Убирает наш блок из hosts."""
    if not os.path.exists(HOSTS_PATH):
        return
    with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    marker_start = "# === FOCUS GUARD START ==="
    marker_end = "# === FOCUS GUARD END ==="

    if marker_start in content and marker_end in content:
        before = content.split(marker_start)[0]
        after = content.split(marker_end)[-1]
        content = before + after
        with open(HOSTS_PATH, "w", encoding="utf-8") as f:
            f.write(content.rstrip() + "\n")
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True)


class ProcessKiller(threading.Thread):
    """Фоновый поток, который убивает нежелательные процессы."""
    def __init__(self, process_names, stop_event):
        super().__init__(daemon=True)
        self.process_names = [p.lower() for p in process_names]
        self.stop_event = stop_event

    def run(self):
        while not self.stop_event.is_set():
            try:
                output = subprocess.check_output(
                    ["tasklist"], creationflags=subprocess.CREATE_NO_WINDOW
                ).decode("cp866", errors="ignore").lower()
                for name in self.process_names:
                    if name in output:
                        subprocess.run(
                            ["taskkill", "/F", "/IM", name],
                            capture_output=True,
                            creationflags=subprocess.CREATE_NO_WINDOW
                        )
            except Exception:
                pass
            time.sleep(2)
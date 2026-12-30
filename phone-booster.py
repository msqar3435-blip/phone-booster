from pathlib import Path
import subprocess
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox


def find_adb_path() -> str:
    candidates = [
        Path.home() / "Downloads" / "platform-tools-latest-windows" / "platform-tools" / "adb.exe",
        Path.home() / "Downloads" / "platform-tools" / "adb.exe",
        Path(r"C:\adb\adb.exe"),
    ]
    for path in candidates:
        if path.exists():
            return str(path)

    downloads = Path.home() / "Downloads"
    if downloads.exists():
        for match in downloads.rglob("adb.exe"):
            return str(match)

    return "adb"


ADB_PATH = find_adb_path()


def run_adb(args):
    try:
        cmd = [ADB_PATH] + args
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
        )
        return result.returncode == 0, (result.stdout + result.stderr).strip()
    except FileNotFoundError:
        return False, f"ملف adb.exe غير موجود! المسار المحاول: {ADB_PATH}"
    except Exception as e:
        return False, str(e)


class PhoneBoosterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Phone Optimizer & Gaming Mode (ADB)")
        self.root.geometry("580x540")
        self.root.configure(bg="#12141a")
        self.root.resizable(False, False)

        tk.Label(
            root,
            text="أداة تحسين الهاتف والألعاب (تأثير حقيقي)",
            font=("Segoe UI", 14, "bold"),
            fg="#00e5ff",
            bg="#12141a",
        ).pack(pady=(14, 4))

        self.status_lbl = tk.Label(
            root,
            text=f"ADB: {ADB_PATH}",
            font=("Segoe UI", 8),
            fg="#94a3b8",
            bg="#12141a",
            wraplength=540,
        )
        self.status_lbl.pack(pady=(0, 10))

        btn_frame = tk.Frame(root, bg="#12141a")
        btn_frame.pack(pady=4)

        btn_style = {
            "font": ("Segoe UI", 10, "bold"),
            "width": 27,
            "height": 2,
            "bd": 0,
            "cursor": "hand2",
        }

        tk.Button(
            btn_frame, text="1. فحص اتصال الهاتف (ADB)",
            bg="#2563eb", fg="white", command=lambda: self.run_task(self.check_device),
            **btn_style
        ).grid(row=0, column=0, padx=8, pady=6)

        tk.Button(
            btn_frame, text="2. تنظيف الكاش والملفات المؤقتة",
            bg="#059669", fg="white", command=lambda: self.run_task(self.clean_temp),
            **btn_style
        ).grid(row=0, column=1, padx=8, pady=6)

        tk.Button(
            btn_frame, text="3. تسريع الواجهة (0.5x)",
            bg="#7c3aed", fg="white", command=lambda: self.run_task(self.speed_up_ui),
            **btn_style
        ).grid(row=1, column=0, padx=8, pady=6)

        tk.Button(
            btn_frame, text="4. تفعيل وضع الألعاب (DND)",
            bg="#ea580c", fg="white", command=lambda: self.run_task(self.gaming_mode),
            **btn_style
        ).grid(row=1, column=1, padx=8, pady=6)

        tk.Button(
            btn_frame, text="5. قياس البنج الحقيقي من الهاتف",
            bg="#0891b2", fg="white", command=lambda: self.run_task(self.check_ping),
            **btn_style
        ).grid(row=2, column=0, padx=8, pady=6)

        tk.Button(
            btn_frame, text="إرجاع الإعدادات للوضع الطبيعي",
            bg="#475569", fg="white", command=lambda: self.run_task(self.restore_default),
            **btn_style
        ).grid(row=2, column=1, padx=8, pady=6)

        tk.Label(
            root, text="سجل التنفيذ:", font=("Segoe UI", 10, "bold"),
            fg="#94a3b8", bg="#12141a", anchor="w"
        ).pack(fill="x", padx=20, pady=(12, 2))

        self.log_box = scrolledtext.ScrolledText(
            root, height=11, bg="#0b0d11", fg="#e2e8f0",
            font=("Consolas", 9), bd=0, insertbackground="white"
        )
        self.log_box.pack(fill="both", expand=True, padx=20, pady=(0, 16))

    def log(self, text):
        self.root.after(0, lambda: (self.log_box.insert(tk.END, text + "\n"), self.log_box.see(tk.END)))

    def set_status(self, text, color):
        self.root.after(0, lambda: self.status_lbl.config(text=text, fg=color))

    def run_task(self, func):
        threading.Thread(target=func, daemon=True).start()

    def check_device(self):
        self.log("--- فحص الأجهزة المتصلة ---")
        ok, out = run_adb(["devices"])
        self.log(out)
        if ok and "\tdevice" in out:
            self.set_status("الحالة: الهاتف متصل وجاهز ✓", "#34d399")
        elif "unauthorized" in out:
            self.set_status("الحالة: وافق على رسالة التصحيح في الهاتف!", "#fbbf24")
        else:
            self.set_status("الحالة: لا يوجد هاتف متصل", "#f87171")

    def clean_temp(self):
        self.log("--- تنظيف الكاش والملفات المؤقتة ---")
        ok, out = run_adb(["shell", "pm", "trim-caches", "9999999999"])
        self.log("تنظيف كاش النظام: " + ("تم" if ok else out))
        ok2, out2 = run_adb(["shell", "rm", "-f", "/sdcard/Download/*.tmp", "/sdcard/Download/*.log"])
        self.log("مسح ملفات .tmp و .log من Download: " + ("تم" if ok2 else out2))

    def speed_up_ui(self):
        self.log("--- تسريع حركات الواجهة ---")
        for key in [
            "window_animation_scale",
            "transition_animation_scale",
            "animator_duration_scale",
        ]:
            ok, out = run_adb(["shell", "settings", "put", "global", key, "0.5"])
            self.log(f"{key} -> 0.5 : " + ("تم" if ok else out))

    def gaming_mode(self):
        self.log("--- تفعيل وضع الألعاب ---")
        ok, out = run_adb(["shell", "cmd", "notification", "set_dnd", "on"])
        self.log("وضع عدم الإزعاج (DND): " + ("مفعل" if ok else out))
        ok2, out2 = run_adb(["shell", "settings", "put", "global", "cached_apps_freezer", "enabled"])
        self.log("تجميد تطبيقات الخلفية: " + ("تم" if ok2 else out2))

    def check_ping(self):
        self.log("--- قياس البنج الحقيقي من داخل الهاتف (4 محاولات) ---")
        ok, out = run_adb(["shell", "ping", "-c", "4", "1.1.1.1"])
        self.log(out if out else "فشل القياس")

    def restore_default(self):
        self.log("--- إرجاع الإعدادات الافتراضية ---")
        for key in [
            "window_animation_scale",
            "transition_animation_scale",
            "animator_duration_scale",
        ]:
            run_adb(["shell", "settings", "put", "global", key, "1.0"])
        run_adb(["shell", "cmd", "notification", "set_dnd", "off"])
        self.log("تم إرجاع السرعة إلى 1.0 وإيقاف عدم الإزعاج ✓")


if __name__ == "__main__":
    root = tk.Tk()
    app = PhoneBoosterApp(root)
    root.mainloop()
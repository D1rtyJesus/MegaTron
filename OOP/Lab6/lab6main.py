import os
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox
from ipc_utils import PORT_OBJ2, PORT_OBJ3, send_msg


class ParamsDialog:
    def __init__(self, parent: tk.Tk, defaults: dict[str, int]):
        self.result: dict[str, int] | None = None
        self.win = tk.Toplevel(parent)
        self.win.title("Параметри генерації")
        self.win.resizable(False, False)
        self.win.transient(parent)
        self.win.grab_set()

        fields = [
            ("nPoint", "Кількість точок (nPoint):"),
            ("xMin", "Мінімальний X (xMin):"),
            ("xMax", "Максимальний X (xMax):"),
            ("yMin", "Мінімальний Y (yMin):"),
            ("yMax", "Максимальний Y (yMax):"),
        ]

        frame = tk.Frame(self.win, padx=12, pady=10)
        frame.pack(fill=tk.BOTH, expand=True)

        self.entries: dict[str, tk.Entry] = {}
        for row_idx, (key, label) in enumerate(fields):
            tk.Label(frame, text=label, anchor="w").grid(row=row_idx, column=0, sticky="w", pady=3, padx=(0, 10))
            ent = tk.Entry(frame, width=14)
            ent.insert(0, str(defaults[key]))
            ent.grid(row=row_idx, column=1, sticky="e", pady=3)
            self.entries[key] = ent

        btns = tk.Frame(frame, pady=8)
        btns.grid(row=len(fields), column=0, columnspan=2, sticky="e")

        tk.Button(btns, text="Виконати", width=10, command=self._on_ok).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(btns, text="Відміна", width=10, command=self.win.destroy).pack(side=tk.LEFT)

        self.win.bind("<Return>", lambda e: self._on_ok())
        self.win.bind("<Escape>", lambda e: self.win.destroy())
        self.entries["nPoint"].focus_set()

        self.win.update_idletasks()
        px = parent.winfo_rootx() + 40
        py = parent.winfo_rooty() + 40
        self.win.geometry(f"+{px}+{py}")

        parent.wait_window(self.win)

    def _on_ok(self):
        try:
            vals = {k: int(e.get().strip()) for k, e in self.entries.items()}
        except ValueError:
            messagebox.showwarning("Помилка", "Усі параметри мають бути цілими числами!", parent=self.win)
            return

        if vals["nPoint"] < 2 or vals["nPoint"] > 500:
            messagebox.showwarning("Помилка", "nPoint має бути в діапазоні від 2 до 500!", parent=self.win)
            return
        if vals["xMin"] >= vals["xMax"]:
            messagebox.showwarning("Помилка", "xMin має бути меншим за xMax!", parent=self.win)
            return
        if vals["yMin"] >= vals["yMax"]:
            messagebox.showwarning("Помилка", "yMin має бути меншим за yMax!", parent=self.win)
            return
        max_unique_x = vals["xMax"] - vals["xMin"] + 1
        if vals["nPoint"] > max_unique_x:
            messagebox.showwarning(
                "Помилка",
                f"Для графіка y=f(x) кількість точок (nPoint) не може перевищувати кількість цілих X у діапазоні ({max_unique_x})!",
                parent=self.win,
            )
            return

        self.result = vals
        self.win.destroy()


class Lab6App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.pid = os.getpid()
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self._busy = False
        self.last_params = {
            "nPoint": 15,
            "xMin": -10,
            "xMax": 10,
            "yMin": -20,
            "yMax": 20,
        }

        self.root.title(f"Lab6 [PID: {self.pid}]")
        self.root.geometry("800x800")

        self._create_menu()
        self._build_ui()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._log(f"Lab6 запущено (PID: {self.pid}). Оберіть «Робота» -> «Ввести параметри...»")

    def _create_menu(self):
        menubar = tk.Menu(self.root)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="Вихід", command=self.on_close)
        menubar.add_cascade(label="Файл", menu=m_file)

        m_work = tk.Menu(menubar, tearoff=0)
        m_work.add_command(label="Ввести параметри...", command=self.on_run_dialog)
        menubar.add_cascade(label="Робота", menu=m_work)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="Про програму", command=self.dialog_info)
        menubar.add_cascade(label="Довідка", menu=m_help)

        self.root.config(menu=menubar)

    def _build_ui(self):
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        self.txt_log = tk.Text(frame, state=tk.DISABLED, font=("Consolas", 9), wrap=tk.WORD)
        sb = tk.Scrollbar(frame, orient=tk.VERTICAL, command=self.txt_log.yview)
        self.txt_log.configure(yscrollcommand=sb.set)
        self.txt_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    def _log(self, text: str):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {text}\n"

        def append():
            if not self.root.winfo_exists():
                return
            self.txt_log.config(state=tk.NORMAL)
            self.txt_log.insert(tk.END, line)
            self.txt_log.see(tk.END)
            self.txt_log.config(state=tk.DISABLED)

        self.root.after(0, append)

    def on_run_dialog(self):
        if self._busy:
            self._log("Попередній розрахунок ще виконується...")
            return
        dlg = ParamsDialog(self.root, self.last_params)
        if dlg.result is None:
            return
        self.last_params = dlg.result
        self._busy = True
        threading.Thread(target=self._run_pipeline, args=(dict(dlg.result),), daemon=True).start()

    def _ensure_process(self, name: str, script_name: str, port: int) -> bool:
        resp = send_msg(port, {"cmd": "PING"}, timeout=0.5)
        if resp and resp.get("status") == "OK":
            self._log(f"{name} вже запущено (PID: {resp.get('pid')})")
            return True

        script_path = os.path.join(self.base_dir, script_name)
        self._log(f"Запуск {name} ({script_name})...")
        subprocess.Popen([sys.executable, script_path], cwd=self.base_dir)

        for _ in range(30):
            time.sleep(0.15)
            resp = send_msg(port, {"cmd": "PING"}, timeout=0.5)
            if resp and resp.get("status") == "OK":
                self._log(f"{name} готовий (PID: {resp.get('pid')})")
                return True

        self._log(f"Помилка: не вдалося підключитись до {name}")
        return False

    def _run_pipeline(self, params: dict[str, int]):
        try:
            if not self._ensure_process("Object2", "object2.py", PORT_OBJ2):
                return

            self._log(
                f"-> Object2: GENERATE n={params['nPoint']}, "
                f"x=[{params['xMin']}..{params['xMax']}], y=[{params['yMin']}..{params['yMax']}]"
            )
            msg = {"cmd": "GENERATE", **params}
            resp2 = send_msg(PORT_OBJ2, msg, timeout=5.0)
            if not resp2 or resp2.get("status") != "OK":
                self._log(f"Error Object2: {resp2}")
                return
            self._log(f"Object2 OK (згенеровано {resp2.get('count')} пар, записано в Clipboard)")

            if not self._ensure_process("Object3", "object3.py", PORT_OBJ3):
                return

            self._log("-> Object3: PLOT (читання з Clipboard)")
            resp3 = send_msg(PORT_OBJ3, {"cmd": "PLOT"}, timeout=5.0)
            if not resp3 or resp3.get("status") != "OK":
                self._log(f"Error Object3: {resp3}")
                return
            self._log(f"Object3 OK (побудовано графік по {resp3.get('count')} точках)")

            self.root.after(0, self.root.focus_force)
        finally:
            self._busy = False

    def dialog_info(self):
        messagebox.showinfo(
            "Про програму",
            "Лабораторна робота №6\nВаріант: 0 (Ж = 28, 28 mod 4 = 0)\n"
            "Система з трьох незалежних програм: Lab6, Object2, Object3"
        )

    def on_close(self):
        send_msg(PORT_OBJ2, {"cmd": "QUIT"}, timeout=0.5)
        send_msg(PORT_OBJ3, {"cmd": "QUIT"}, timeout=0.5)
        if self.root.winfo_exists():
            self.root.destroy()


if __name__ == "__main__":
    tk_root = tk.Tk()
    app = Lab6App(tk_root)
    tk_root.mainloop()

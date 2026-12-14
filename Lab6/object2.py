import os
import random
import threading
import tkinter as tk
from tkinter import ttk
from ipc_utils import PORT_OBJ2, MessageServer, clipboard_write


class Object2App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.pid = os.getpid()
        self.root.title(f"Object2 — Генератор даних [PID: {self.pid}]")
        self.root.geometry("410x450+40+340")
        self.root.configure(bg="#F7F8FA")

        self.points: list[tuple[int, int]] = []
        self.last_clip_text = ""

        self._build_ui()

        self.server = MessageServer(PORT_OBJ2, self._on_ipc_message)
        self.server.start()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self):
        top = tk.Frame(self.root, bg="#1E293B", padx=10, pady=8)
        top.pack(fill=tk.X)

        self.lbl_state = tk.Label(
            top,
            text="Стан: очікування команди від Lab6",
            bg="#1E293B",
            fg="#E2E8F0",
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        self.lbl_state.pack(fill=tk.X)

        mid = tk.Frame(self.root, bg="#F7F8FA", padx=8, pady=8)
        mid.pack(fill=tk.BOTH, expand=True)

        cols = ("idx", "x", "y")
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", height=12)
        self.tree.heading("idx", text="№")
        self.tree.heading("x", text="X")
        self.tree.heading("y", text="Y")
        self.tree.column("idx", width=55, anchor=tk.CENTER)
        self.tree.column("x", width=145, anchor=tk.CENTER)
        self.tree.column("y", width=145, anchor=tk.CENTER)

        self.tree.tag_configure("odd", background="#FFFFFF")
        self.tree.tag_configure("even", background="#EEF2F6")

        sb = ttk.Scrollbar(mid, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        bot = tk.Frame(self.root, bg="#E2E8F0", padx=10, pady=7)
        bot.pack(fill=tk.X)

        self.lbl_stats = tk.Label(
            bot,
            text="Точок: 0 | Clipboard: порожній",
            bg="#E2E8F0",
            fg="#1E293B",
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.lbl_stats.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.btn_recopy = tk.Button(
            bot,
            text="У буфер",
            bg="#0F766E",
            fg="white",
            relief=tk.FLAT,
            padx=8,
            command=self._copy_again,
        )
        self.btn_recopy.pack(side=tk.RIGHT)

    def _on_ipc_message(self, msg: dict) -> dict:
        cmd = msg.get("cmd", "")
        if cmd == "PING":
            return {"status": "OK", "pid": self.pid}

        if cmd == "QUIT":
            self.root.after(0, self.on_close)
            return {"status": "OK"}

        if cmd == "GENERATE":
            n = int(msg["nPoint"])
            x_min = int(msg["xMin"])
            x_max = int(msg["xMax"])
            y_min = int(msg["yMin"])
            y_max = int(msg["yMax"])

            done = threading.Event()
            err_box: list[str] = []

            def run_on_ui():
                try:
                    self._generate_and_store(n, x_min, x_max, y_min, y_max)
                except Exception as exc:
                    err_box.append(str(exc))
                finally:
                    done.set()

            self.root.after(0, run_on_ui)
            done.wait(timeout=5.0)
            if err_box:
                return {"status": "ERR", "error": err_box[0]}
            return {"status": "OK", "count": len(self.points), "pid": self.pid}

        return {"status": "ERR", "error": f"Unknown cmd: {cmd}"}

    def _generate_and_store(self, n: int, x_min: int, x_max: int, y_min: int, y_max: int):
        self.lbl_state.config(text=f"Стан: генерація {n} точок...")
        self.points = [
            (random.randint(x_min, x_max), random.randint(y_min, y_max))
            for _ in range(n)
        ]

        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        lines = []
        for i, (x, y) in enumerate(self.points, start=1):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", tk.END, values=(i, x, y), tags=(tag,))
            lines.append(f"{x}\t{y}")

        self.last_clip_text = "\n".join(lines)
        clipboard_write(self.last_clip_text)

        xs = [p[0] for p in self.points]
        ys = [p[1] for p in self.points]
        avg_y = sum(ys) / len(ys) if ys else 0.0
        self.lbl_stats.config(
            text=f"Точок: {len(self.points)} | X:[{min(xs)}..{max(xs)}] Y:[{min(ys)}..{max(ys)}] avgY={avg_y:.1f}"
        )
        self.lbl_state.config(text=f"Стан: записано в Clipboard ({len(self.last_clip_text)} симв.)")
        self.root.lift()

    def _copy_again(self):
        if self.last_clip_text:
            clipboard_write(self.last_clip_text)
            self.lbl_state.config(text="Стан: повторно скопійовано в Clipboard")

    def on_close(self):
        self.server.stop()
        if self.root.winfo_exists():
            self.root.destroy()


if __name__ == "__main__":
    tk_root = tk.Tk()
    app = Object2App(tk_root)
    tk_root.mainloop()

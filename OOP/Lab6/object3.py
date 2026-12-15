import os
import threading
import tkinter as tk
from ipc_utils import PORT_OBJ3, MessageServer, clipboard_read


class Object3App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.pid = os.getpid()
        self.root.title(f"Object3 [PID: {self.pid}]")
        self.root.geometry("760x660+460+60")

        self.points: list[tuple[int, int]] = []
        self.screen_pts: list[tuple[float, float, int, int]] = []

        self._build_ui()

        self.server = MessageServer(PORT_OBJ3, self._on_ipc_message)
        self.server.start()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self):
        bot = tk.Frame(self.root)
        bot.pack(side=tk.BOTTOM, fill=tk.X, padx=6, pady=(0, 6))

        self.lbl_info = tk.Label(bot, text="Очікування даних із Clipboard...", anchor="w")
        self.lbl_info.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.lbl_hover = tk.Label(bot, text="", anchor="e")
        self.lbl_hover.pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(self.root, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        self.canvas.bind("<Configure>", lambda e: self._draw_plot())
        self.canvas.bind("<Motion>", self._on_mouse_move)

    def _on_ipc_message(self, msg: dict) -> dict:
        cmd = msg.get("cmd", "")
        if cmd == "PING":
            return {"status": "OK", "pid": self.pid}

        if cmd == "QUIT":
            self.root.after(0, self.on_close)
            return {"status": "OK"}

        if cmd == "PLOT":
            done = threading.Event()
            err_box: list[str] = []

            def run_on_ui():
                try:
                    self._load_and_plot()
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

    def _load_and_plot(self):
        raw = clipboard_read()
        pts: list[tuple[int, int]] = []
        for line in raw.splitlines():
            parts = line.strip().split()
            if len(parts) >= 2:
                try:
                    pts.append((int(parts[0]), int(parts[1])))
                except ValueError:
                    continue

        pts.sort(key=lambda p: (p[0], p[1]))
        self.points = pts
        self._draw_plot()
        self.lbl_info.config(text=f"Графік y = f(x) | Точок з Clipboard: {len(self.points)}")
        self.root.deiconify()
        self.root.lift()

    def _draw_plot(self):
        c = self.canvas
        c.delete("all")
        self.screen_pts.clear()

        w = c.winfo_width()
        h = c.winfo_height()
        if w < 100 or h < 100:
            return

        if not self.points:
            c.create_text(w // 2, h // 2, text="Немає даних для графіка", fill="gray")
            return

        pad_l, pad_r, pad_t, pad_b = 65, 38, 36, 50
        pw = w - pad_l - pad_r
        ph = h - pad_t - pad_b

        xs = [p[0] for p in self.points]
        ys = [p[1] for p in self.points]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)

        if x_min == x_max:
            x_min -= 1
            x_max += 1
        if y_min == y_max:
            y_min -= 1
            y_max += 1

        def fmt_tick(val: float) -> str:
            return str(int(round(val))) if abs(val - round(val)) < 1e-6 else f"{val:.1f}"

        def to_sx(val: float) -> float:
            return pad_l + (val - x_min) / (x_max - x_min) * pw

        def to_sy(val: float) -> float:
            return pad_t + ph - (val - y_min) / (y_max - y_min) * ph

        ticks = 6
        for i in range(ticks + 1):
            frac = i / ticks
            gx = pad_l + frac * pw
            xv = x_min + frac * (x_max - x_min)
            c.create_line(gx, pad_t, gx, pad_t + ph, fill="#e5e5e5")
            c.create_line(gx, pad_t + ph - 4, gx, pad_t + ph + 4, fill="black")
            c.create_text(gx, pad_t + ph + 16, text=fmt_tick(xv), font=("Segoe UI", 8))

            gy = pad_t + ph - frac * ph
            yv = y_min + frac * (y_max - y_min)
            c.create_line(pad_l, gy, pad_l + pw, gy, fill="#e5e5e5")
            c.create_line(pad_l - 4, gy, pad_l + 4, gy, fill="black")
            c.create_text(pad_l - 10, gy, text=fmt_tick(yv), anchor="e", font=("Segoe UI", 8))

        axis_y = to_sy(0) if y_min <= 0 <= y_max else pad_t + ph
        axis_x = to_sx(0) if x_min <= 0 <= x_max else pad_l

        c.create_line(pad_l, axis_y, pad_l + pw + 12, axis_y, fill="black", width=2, arrow=tk.LAST)
        c.create_line(axis_x, pad_t + ph, axis_x, pad_t - 12, fill="black", width=2, arrow=tk.LAST)
        c.create_text(pad_l + pw + 22, axis_y, text="X", font=("Segoe UI", 9, "bold"))
        c.create_text(axis_x, pad_t - 22, text="Y", font=("Segoe UI", 9, "bold"))

        c.create_rectangle(pad_l, pad_t, pad_l + pw, pad_t + ph, outline="#999999")

        coords = []
        for x, y in self.points:
            sx, sy = to_sx(x), to_sy(y)
            coords.extend([sx, sy])
            self.screen_pts.append((sx, sy, x, y))

        if len(coords) >= 4:
            c.create_line(*coords, fill="#1f4e79", width=2)

        r = 3 if len(self.points) > 40 else 4
        for sx, sy, _, _ in self.screen_pts:
            c.create_oval(sx - r, sy - r, sx + r, sy + r, fill="orange", outline="black", width=1)

    def _on_mouse_move(self, event):
        best = None
        best_d2 = 12 * 12
        for sx, sy, x, y in self.screen_pts:
            d2 = (event.x - sx) ** 2 + (event.y - sy) ** 2
            if d2 <= best_d2:
                best_d2 = d2
                best = (x, y)
        if best is not None:
            self.lbl_hover.config(text=f"Точка: ({best[0]}, {best[1]})")
        else:
            self.lbl_hover.config(text="")

    def on_close(self):
        self.server.stop()
        if self.root.winfo_exists():
            self.root.destroy()


if __name__ == "__main__":
    tk_root = tk.Tk()
    app = Object3App(tk_root)
    tk_root.mainloop()

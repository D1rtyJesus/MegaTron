import csv
import tkinter as tk
from tkinter import messagebox
from lab5shapes import Shape

N = 129


class MyEditor:
    _instance: "MyEditor | None" = None
    _allow_init: bool = False

    def __init__(self, parent: tk.Widget):
        if not MyEditor._allow_init:
            raise RuntimeError("Використовуйте MyEditor.get_instance(parent)")

        self.canvas = tk.Canvas(parent, bg="white")
        self.pcshape: list[Shape] = []
        self.prototype: Shape | None = None
        self.cur_shape: Shape | None = None

        self.is_draw = False
        self.x0 = 0
        self.y0 = 0

        self.selected_idx: int = -1
        self.on_change_cb = None

        self.canvas.bind("<ButtonPress-1>", self.on_lbutton_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_lbutton_up)

    @classmethod
    def get_instance(cls, parent: tk.Widget | None = None) -> "MyEditor":
        if cls._instance is None:
            if parent is None:
                raise ValueError("Для першого створення MyEditor потрібен parent")
            cls._allow_init = True
            try:
                cls._instance = cls(parent)
            finally:
                cls._allow_init = False
        return cls._instance

    def _notify_change(self) -> None:
        if self.on_change_cb is not None:
            self.on_change_cb()

    def start(self, shape: Shape) -> None:
        self.prototype = shape

    def on_lbutton_down(self, event):
        if self.prototype is None:
            return
        if len(self.pcshape) >= N:
            messagebox.showwarning("Error", f"Переповнення статичного масиву ({N} елементів)!")
            return

        self.x0 = event.x
        self.y0 = event.y
        self.cur_shape = self.prototype.clone()
        self.cur_shape.set_coords(self.x0, self.y0, self.x0, self.y0)

        if self.cur_shape.is_point():
            self.pcshape.append(self.cur_shape)
            self.cur_shape.show(self.canvas)
            self.cur_shape = None
            self.is_draw = False
            self._notify_change()
            return

        self.is_draw = True

    def on_mouse_move(self, event):
        if not self.is_draw or self.cur_shape is None:
            return

        self.canvas.delete("trail")
        self.cur_shape.set_coords(self.x0, self.y0, event.x, event.y)
        self.cur_shape.show(self.canvas, trail=True)

    def on_lbutton_up(self, event):
        if not self.is_draw or self.cur_shape is None:
            return

        self.is_draw = False
        self.canvas.delete("trail")

        if len(self.pcshape) < N:
            self.cur_shape.set_coords(self.x0, self.y0, event.x, event.y)
            self.pcshape.append(self.cur_shape)

        self.cur_shape = None
        self.redraw_all()
        self._notify_change()

    def redraw_all(self):
        self.canvas.delete("all")
        for i, s in enumerate(self.pcshape):
            s.show(self.canvas, selected=(i == self.selected_idx))

    def clear(self):
        self.pcshape.clear()
        self.cur_shape = None
        self.is_draw = False
        self.selected_idx = -1
        self.canvas.delete("all")
        self._notify_change()

    def select_shape(self, idx: int) -> None:
        if 0 <= idx < len(self.pcshape):
            self.selected_idx = idx
        else:
            self.selected_idx = -1
        self.redraw_all()

    def remove_shape(self, idx: int) -> None:
        if 0 <= idx < len(self.pcshape):
            del self.pcshape[idx]
            self.selected_idx = -1
            self.redraw_all()
            self._notify_change()

    def get_table_rows(self) -> list[tuple[str, int, int, int, int]]:
        return [(s.get_name(), s.xs1, s.ys1, s.xs2, s.ys2) for s in self.pcshape]

    def save_csv(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Назва", "x1", "y1", "x2", "y2"])
            for s in self.pcshape:
                writer.writerow([s.get_name(), s.xs1, s.ys1, s.xs2, s.ys2])

    def load_csv(self, filepath: str, shapes_map: dict[str, type[Shape]]) -> int:
        loaded: list[Shape] = []
        with open(filepath, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) < 5:
                    continue
                name = row[0].strip()
                if name == "Назва" or name not in shapes_map:
                    continue
                if len(loaded) >= N:
                    break
                try:
                    x1, y1, x2, y2 = int(row[1]), int(row[2]), int(row[3]), int(row[4])
                except ValueError:
                    continue
                obj = shapes_map[name]()
                obj.set_coords(x1, y1, x2, y2)
                loaded.append(obj)

        self.pcshape = loaded
        self.selected_idx = -1
        self.redraw_all()
        self._notify_change()
        return len(loaded)

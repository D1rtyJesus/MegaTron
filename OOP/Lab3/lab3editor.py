import tkinter as tk
from tkinter import messagebox
from lab3shapes import Shape, PointShape, LineShape, RectShape, EllipseShape

N = 129


class ShapeEditor:
    def __init__(self, parent: tk.Widget):
        self.canvas = tk.Canvas(parent, bg="white")
        self.pcshape: list[Shape] = []
        self.current_tool = "Крапка"

        self.is_draw = False
        self.x0 = 0
        self.y0 = 0
        self.temp_id = None

        self.canvas.bind("<ButtonPress-1>", self.on_lbutton_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_lbutton_up)

    def on_lbutton_down(self, event):
        if len(self.pcshape) >= N:
            messagebox.showwarning("Помилка", f"Переповнення статичного масиву ({N} елементів)!")
            return

        self.is_draw = True
        self.x0 = event.x
        self.y0 = event.y

        if self.current_tool == "Крапка":
            pt = PointShape()
            pt.set_coords(self.x0, self.y0, self.x0, self.y0)
            self.pcshape.append(pt)
            pt.show(self.canvas)
            self.is_draw = False

    def on_mouse_move(self, event):
        if not self.is_draw:
            return

        if self.temp_id is not None:
            self.canvas.delete(self.temp_id)

        t = self.current_tool

        if t == "Лінія":
            self.temp_id = self.canvas.create_line(
                self.x0, self.y0, event.x, event.y,
                fill="red", width=1
            )
        elif t == "Прямокутник":
            a = abs(event.x - self.x0)
            b = abs(event.y - self.y0)
            self.temp_id = self.canvas.create_rectangle(
                self.x0 - a, self.y0 - b,
                self.x0 + a, self.y0 + b,
                outline="red", width=1
            )
        elif t == "Еліпс":
            self.temp_id = self.canvas.create_oval(
                self.x0, self.y0, event.x, event.y,
                outline="red", width=1
            )

    def on_lbutton_up(self, event):
        if not self.is_draw:
            return

        self.is_draw = False

        if self.temp_id is not None:
            self.canvas.delete(self.temp_id)
            self.temp_id = None

        if len(self.pcshape) >= N:
            return

        t = self.current_tool
        item_1 = None

        if t == "Лінія":
            item_1 = LineShape()
        elif t == "Прямокутник":
            item_1 = RectShape()
        elif t == "Еліпс":
            item_1 = EllipseShape()

        if item_1:
            item_1.set_coords(self.x0, self.y0, event.x, event.y)
            self.pcshape.append(item_1)

        self.redraw_all()

    def redraw_all(self):
        self.canvas.delete("all")
        for s in self.pcshape:
            s.show(self.canvas)

    def clear(self):
        self.pcshape.clear()
        self.canvas.delete("all")